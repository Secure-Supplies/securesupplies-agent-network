from __future__ import annotations

import json
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.durable_ingestion_spec import (
    MAX_SQLITE_INTEGER,
    DurableLedger,
    DurableIngestionError,
    IngestionConfig,
    InvalidEventError,
    LeaseBusyError,
    StaleFenceError,
    build_event_key,
    process_batch,
    process_batch_file,
    inspect_runner_environment,
    strict_json_loads,
)


class MemorySink:
    def __init__(self):
        self.seen = {}

    def commit_once(self, event_key, payload, fencing_token, fence_epoch):
        self.seen.setdefault(event_key, payload)


class DurableIngestionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "ledger.sqlite3"
        self.config = IngestionConfig(self.db, lease_ttl_seconds=10, max_retries_before_dlq=2)
        self.ledger = DurableLedger(self.config)

    def tearDown(self):
        self.tmp.cleanup()

    def event(self, event_id="evt-1"):
        return {"source": "github", "event_id": event_id, "payload": {"action": "opened"}}

    def test_strict_json_rejects_duplicate_keys_and_nonfinite_values(self):
        with self.assertRaises(InvalidEventError):
            strict_json_loads('{"source":"a","source":"b"}')
        with self.assertRaises(InvalidEventError):
            strict_json_loads('{"value":NaN}')

    def test_event_key_is_stable_and_source_scoped(self):
        self.assertEqual(build_event_key(self.event()), build_event_key(self.event()))
        self.assertNotEqual(build_event_key(self.event()), build_event_key(
            {"source": "discord", "event_id": "evt-1"}
        ))

    def test_atomic_lease_and_monotonic_reclaim_fences_stale_owner(self):
        token1, epoch1 = self.ledger.acquire_or_reclaim("worker-a", ttl_seconds=2, now=100)
        with self.assertRaises(LeaseBusyError):
            DurableLedger(self.config).acquire_or_reclaim("worker-b", now=101)
        token2, epoch2 = DurableLedger(self.config).acquire_or_reclaim(
            "worker-b", ttl_seconds=5, now=103
        )
        self.assertEqual(epoch2, epoch1 + 1)
        self.assertNotEqual(token1, token2)
        with self.assertRaises(StaleFenceError):
            self.ledger.begin_event(build_event_key(self.event()), self.event(), token1, now=104)

    def test_process_batch_rejects_owner_mismatch(self):
        token, _ = self.ledger.acquire_or_reclaim("worker-a")
        with self.assertRaises(StaleFenceError):
            process_batch([self.event()], self.ledger, MemorySink(), "worker-b", token)

    def test_committed_event_replay_is_skipped(self):
        token, _ = self.ledger.acquire_or_reclaim("worker-a")
        sink = MemorySink()
        first = process_batch([self.event()], self.ledger, sink, "worker-a", token)
        second = process_batch([self.event()], self.ledger, sink, "worker-a", token)
        self.assertEqual(first.committed, 1)
        self.assertEqual(second.replay_skipped, 1)
        self.assertEqual(len(sink.seen), 1)

    def test_retry_then_dead_letter_exhaustion(self):
        token, _ = self.ledger.acquire_or_reclaim("worker-a")
        event = self.event()
        key = build_event_key(event)
        for expected in ("retry", "dlq_exhausted"):
            self.assertTrue(self.ledger.begin_event(key, event, token))
            self.assertEqual(
                self.ledger.record_failure_and_retry(key, token, "simulated sink failure"),
                expected,
            )
        with self.assertRaises(StaleFenceError):
            self.ledger.mark_committed(key, token)

    def test_preflight_rejects_bad_batch_before_any_sink_side_effect(self):
        token, _ = self.ledger.acquire_or_reclaim("worker-a")
        sink = MemorySink()
        with self.assertRaises(InvalidEventError):
            process_batch([self.event(), {"source": "", "event_id": "bad"}],
                          self.ledger, sink, "worker-a", token)
        self.assertEqual(sink.seen, {})
        self.assertEqual(self.ledger.snapshot().get("in_flight", 0), 0)

    def test_process_json_array_and_jsonl_files(self):
        token, _ = self.ledger.acquire_or_reclaim("worker-a")
        sink = MemorySink()
        array_file = Path(self.tmp.name) / "batch.json"
        array_file.write_text(json.dumps([self.event("a"), self.event("b")]), encoding="utf-8")
        summary = process_batch_file(array_file, self.ledger, sink, "worker-a", token)
        self.assertEqual(summary.committed, 2)
        jsonl_file = Path(self.tmp.name) / "batch.jsonl"
        jsonl_file.write_text(json.dumps(self.event("c")) + "\n", encoding="utf-8")
        summary2 = process_batch_file(jsonl_file, self.ledger, sink, "worker-a", token)
        self.assertEqual(summary2.committed, 1)

    def test_schema_v2_accepts_exact_signed_64_bit_epoch_boundary(self):
        token, epoch = self.ledger.acquire_or_reclaim("worker-a")
        key = build_event_key(self.event("boundary"))
        self.ledger.begin_event(key, self.event("boundary"), token)
        with sqlite3.connect(self.db) as conn:
            conn.execute(
                "UPDATE event_state SET fence_epoch=? WHERE event_key=?",
                (MAX_SQLITE_INTEGER, key),
            )
        with sqlite3.connect(self.db) as conn:
            value = conn.execute(
                "SELECT fence_epoch FROM event_state WHERE event_key=?", (key,)
            ).fetchone()[0]
        self.assertEqual(value, MAX_SQLITE_INTEGER)

    def test_legacy_migration_quarantines_malformed_and_oversized_epochs(self):
        legacy = Path(self.tmp.name) / "legacy.sqlite3"
        with sqlite3.connect(legacy) as conn:
            conn.execute("""
                CREATE TABLE event_state (
                    event_key TEXT PRIMARY KEY, status TEXT, fencing_token TEXT,
                    fence_epoch TEXT, first_seen_ts REAL, last_attempt_ts REAL,
                    retry_count INTEGER
                )
            """)
            conn.executemany(
                "INSERT INTO event_state VALUES(?,?,?,?,?,?,?)",
                [
                    ("valid", "retry", None, "7", 1, 1, 0),
                    ("boundary", "retry", None, "9223372036854775807", 1, 1, 0),
                    ("bad-text", "retry", None, "not-an-int", 1, 1, 0),
                    ("too-large", "retry", None, "9223372036854775808", 1, 1, 0),
                    ("negative", "retry", None, "-1", 1, 1, 0),
                ],
            )
        migrated = DurableLedger(IngestionConfig(legacy))
        snap = migrated.snapshot()
        self.assertEqual(snap["schema_version"], 2)
        self.assertEqual(snap["quarantined"], 3)
        with sqlite3.connect(legacy) as conn:
            keys = {row[0] for row in conn.execute("SELECT event_key FROM event_state")}
        self.assertEqual(keys, {"valid", "boundary"})
        with sqlite3.connect(legacy) as conn:
            boundary = conn.execute(
                "SELECT fence_epoch FROM event_state WHERE event_key='boundary'"
            ).fetchone()[0]
        self.assertEqual(int(boundary), MAX_SQLITE_INTEGER)

    def test_lease_epoch_ceiling_is_checked_before_sqlite_binding(self):
        self.ledger.acquire_or_reclaim("worker-a")
        with sqlite3.connect(self.db) as conn:
            conn.execute(
                "UPDATE lease_state SET fence_epoch=? WHERE lease_name='ingestion'",
                (MAX_SQLITE_INTEGER,),
            )
        with self.assertRaises(DurableIngestionError):
            self.ledger.acquire_or_reclaim("worker-next", now=10**12)


if __name__ == "__main__":
    if sys.argv[1:] == ["--inspect-runner"]:
        print(json.dumps(inspect_runner_environment(), sort_keys=True))
        raise SystemExit(0)
    unittest.main()
