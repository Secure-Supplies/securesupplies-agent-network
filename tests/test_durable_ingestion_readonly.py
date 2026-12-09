from __future__ import annotations

import os
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.durable_ingestion_spec import DurableIngestionError, DurableLedger, IngestionConfig, build_event_key, process_batch
from tools.durable_ingestion_readonly import (
    ReadOnlyInspectionError,
    ReadOnlyLedgerInspector,
    read_only_capability_status,
)


class MemorySink:
    def commit_once(self, event_key, payload, fencing_token, fence_epoch):
        return None


class ReadOnlyLedgerInspectionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "ledger.sqlite3"
        self.ledger = DurableLedger(IngestionConfig(self.db, max_retries_before_dlq=1))
        self.token, _ = self.ledger.acquire_or_reclaim("readonly-test-owner")
        self.event = {"source": "github", "event_id": "readonly-evt-1", "payload": {"action": "opened"}}
        self.key = build_event_key(self.event)
        process_batch([self.event], self.ledger, MemorySink(), "readonly-test-owner", self.token)
        process_batch([self.event], self.ledger, MemorySink(), "readonly-test-owner", self.token)
        failed_event = {"source": "github", "event_id": "readonly-dlq-1", "payload": {"action": "failed"}}
        failed_key = build_event_key(failed_event)
        self.ledger.begin_event(failed_key, failed_event, self.token)
        self.ledger.record_failure_and_retry(failed_key, self.token, "test exhaustion")
        with sqlite3.connect(self.db) as conn:
            conn.execute(
                "INSERT INTO event_quarantine(event_key,quarantined_at,reason,row_json) VALUES(?,?,?,?)",
                ("legacy-bad", 1.0, "test quarantine", "{}"),
            )
        self.inspector = ReadOnlyLedgerInspector(self.db)

    def tearDown(self):
        self.tmp.cleanup()

    def test_checkpoint_reports_schema_and_event_counts(self):
        result = self.inspector.checkpoint_state()
        self.assertEqual(result["status"], "READ_ONLY_INSPECTION")
        self.assertEqual(result["schema_version"], "2")
        self.assertEqual(result["event_status_counts"]["committed"], 1)
        self.assertIn("derived read-only summary", result["checkpoint_semantics"])

    def test_lease_state_redacts_fencing_token(self):
        result = self.inspector.lease_state()
        self.assertEqual(result["owner"], "readonly-test-owner")
        self.assertTrue(result["fencing_token_present"])
        self.assertEqual(result["fencing_token"], "REDACTED")
        self.assertNotEqual(result["fencing_token"], self.token)

    def test_idempotency_status_and_unknown_key(self):
        result = self.inspector.idempotency_status(self.key)
        self.assertEqual(result["status"], "committed")
        self.assertEqual(result["replay_count"], 1)
        self.assertTrue(result["is_terminal"])
        missing = self.inspector.idempotency_status("github:missing")
        self.assertEqual(missing["status"], "NOT_FOUND")

    def test_dead_letter_and_quarantine_counts(self):
        result = self.inspector.counts()
        self.assertEqual(result["dlq_exhausted"], 1)
        self.assertEqual(result["quarantined"], 1)

    def test_readonly_connection_rejects_update(self):
        with self.inspector._connect() as conn:
            with self.assertRaises(sqlite3.OperationalError):
                conn.execute("UPDATE event_state SET status='tampered' WHERE event_key=?", (self.key,))
        self.assertEqual(self.inspector.idempotency_status(self.key)["status"], "committed")

    def test_invalid_or_oversized_event_key_rejected(self):
        for value in ("", " " , "x" * 513, None):
            with self.subTest(value=value), self.assertRaises(ReadOnlyInspectionError):
                self.inspector.idempotency_status(value)

    def test_missing_database_is_not_created(self):
        missing = Path(self.tmp.name) / "missing.sqlite3"
        with self.assertRaises(ReadOnlyInspectionError):
            ReadOnlyLedgerInspector(missing)
        self.assertFalse(missing.exists())

    def test_read_only_capabilities_fail_closed_if_workers_enabled(self):
        with patch.dict(os.environ, {"SSG_WORKERS_ENABLED": "true", "SSG_LIVE_EXECUTION_ENABLED": "false", "SSG_MAX_SPEND_USD": "0.00"}):
            with self.assertRaises(DurableIngestionError):
                read_only_capability_status()

    def test_read_only_capabilities_separate_global_accounting(self):
        with patch.dict(os.environ, {"SSG_WORKERS_ENABLED": "false", "SSG_LIVE_EXECUTION_ENABLED": "false", "SSG_MAX_SPEND_USD": "0.00"}):
            result = read_only_capability_status()
        self.assertEqual(result["role"], "READ_ONLY_INSPECTOR")
        self.assertFalse(result["mutations_available"])
        self.assertFalse(result["live_sinks_available"])
        self.assertEqual(result["global_verified_cycles"], 0)
        self.assertEqual(result["global_verified_cycles_status"], "NOT_ESTABLISHED")
        self.assertEqual(result["global_verified_conversions"], "NOT_ESTABLISHED")


if __name__ == "__main__":
    unittest.main()
