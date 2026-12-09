from __future__ import annotations

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts.track_b_durable_ledger import (
    ALLOWED_CHANNELS,
    ENTITY_TO_TAB,
    TAB_HEADERS,
    DurableSixTabLedger,
    WebhookLedgerError,
    compute_canonical_idempotency_key,
    parse_strict_bool,
)


class TrackBDurableLedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "track-b.sqlite3"
        self.ledger = DurableSixTabLedger(self.db)
        self.payload = {
            "channel": "telegram",
            "entity_type": "agent",
            "external_event_id": "tg-update-1001",
            "actor_handle": "@agent-alpha",
            "timestamp_iso": "2026-12-09T11:00:00Z",
            "summary": "Agent registration observation",
            "verified_conversion": True,
            "record": {"bot_or_agent_id": "agent-001", "display_name": "Agent Alpha", "platform": "telegram", "role_or_scope": "discovery", "status": "OBSERVED", "health_status": "UNKNOWN", "owner": "human-owner", "notes": "unverified source event"},
        }

    def tearDown(self):
        self.tmp.cleanup()

    def test_exact_six_tab_names_and_headers(self):
        self.assertEqual(set(TAB_HEADERS), {"Bots_Agents", "Collaborations", "Network_Directory", "Affiliates", "Jobs", "Event_Log"})
        self.assertEqual(len(TAB_HEADERS["Bots_Agents"]), 13)
        self.assertEqual(len(TAB_HEADERS["Collaborations"]), 14)
        self.assertEqual(len(TAB_HEADERS["Network_Directory"]), 13)
        self.assertEqual(len(TAB_HEADERS["Affiliates"]), 14)
        self.assertEqual(len(TAB_HEADERS["Jobs"]), 13)
        self.assertEqual(len(TAB_HEADERS["Event_Log"]), 9)

    def test_all_allowed_channels_and_entity_routes(self):
        self.assertEqual(ALLOWED_CHANNELS, {"telegram", "discord", "slack", "github_actions"})
        self.assertEqual(ENTITY_TO_TAB["agent"], "Bots_Agents")
        self.assertEqual(ENTITY_TO_TAB["collaboration"], "Collaborations")
        self.assertEqual(ENTITY_TO_TAB["directory"], "Network_Directory")
        self.assertEqual(ENTITY_TO_TAB["affiliate"], "Affiliates")
        self.assertEqual(ENTITY_TO_TAB["job"], "Jobs")
        self.assertEqual(ENTITY_TO_TAB["event"], "Event_Log")

    def test_strict_boolean_parser(self):
        self.assertTrue(parse_strict_bool(True))
        self.assertTrue(parse_strict_bool("true"))
        self.assertTrue(parse_strict_bool("1"))
        for value in (False, "false", "0", "no", "", 0, 1):
            parse_strict_bool(value)
        for value in ("maybe", "yes", 2, [], {}):
            with self.assertRaises(WebhookLedgerError):
                parse_strict_bool(value)

    def test_sender_cannot_self_verify_even_with_true_boolean(self):
        status, record = self.ledger.record_webhook_observation(self.payload)
        self.assertEqual(status, "OBSERVATION_RECORDED")
        self.assertFalse(record["verified_conversion"])
        self.assertEqual(record["verification_status"], "UNVERIFIED_OBSERVATION")
        event_row = self.ledger.tab_rows("Event_Log")[0]
        self.assertEqual(event_row[-1], "UNVERIFIED_OBSERVATION")

    def test_false_string_never_becomes_true(self):
        payload = dict(self.payload, external_event_id="tg-false", verified_conversion="false")
        _, record = self.ledger.record_webhook_observation(payload)
        self.assertFalse(record["verified_conversion"])

    def test_ambiguous_boolean_is_rejected(self):
        payload = dict(self.payload, verified_conversion="sometimes")
        with self.assertRaises(WebhookLedgerError):
            self.ledger.record_webhook_observation(payload)

    def test_idempotency_key_excludes_mutable_actor(self):
        first = compute_canonical_idempotency_key("telegram", "evt-1", "agent")
        second = compute_canonical_idempotency_key("telegram", "evt-1", "agent")
        self.assertEqual(first, second)

    def test_duplicate_delivery_survives_process_restart_and_returns_original(self):
        status1, record1 = self.ledger.record_webhook_observation(self.payload)
        self.assertEqual(status1, "OBSERVATION_RECORDED")
        restarted = DurableSixTabLedger(self.db)
        changed_actor = dict(self.payload, actor_handle="@changed-actor")
        status2, record2 = restarted.record_webhook_observation(changed_actor)
        self.assertEqual(status2, "DUPLICATE_CONFLICT")
        self.assertEqual(record2["actor_handle"], "@agent-alpha")
        self.assertEqual(record2["idempotency_key"], record1["idempotency_key"])
        self.assertEqual(restarted.duplicate_delivery_count(), 1)

    def test_exact_duplicate_is_skipped_durably(self):
        self.ledger.record_webhook_observation(self.payload)
        status, _ = DurableSixTabLedger(self.db).record_webhook_observation(self.payload)
        self.assertEqual(status, "DUPLICATE_SKIPPED")
        self.assertEqual(self.ledger.tab_row_counts()["Bots_Agents"], 1)
        self.assertEqual(self.ledger.tab_row_counts()["Event_Log"], 1)

    def test_row_lengths_and_order_match_real_sheet_headers(self):
        self.ledger.record_webhook_observation(self.payload)
        rows = self.ledger.tab_rows("Bots_Agents")
        self.assertEqual(len(rows[0]), len(TAB_HEADERS["Bots_Agents"]))
        values = dict(zip(TAB_HEADERS["Bots_Agents"], rows[0]))
        self.assertEqual(values["bot_or_agent_id"], "agent-001")
        self.assertEqual(values["source_channel"], "telegram")
        self.assertEqual(values["event_id"], "tg-update-1001")

    def test_every_entity_type_projects_to_exact_header_width(self):
        cases = [
            ("collaboration", {"collab_title": "Pilot"}),
            ("directory", {"entity_name": "Partner"}),
            ("affiliate", {"affiliate_name": "Referrer", "clicks_or_leads": 0}),
            ("job", {"job_title": "Review"}),
            ("event", {}),
        ]
        for index, (entity, record) in enumerate(cases):
            payload = {"channel": "discord", "entity_type": entity, "external_event_id": f"evt-{index}", "record": record}
            self.ledger.record_webhook_observation(payload)
            tab = ENTITY_TO_TAB[entity]
            row = self.ledger.tab_rows(tab)[-1]
            self.assertEqual(len(row), len(TAB_HEADERS[tab]), entity)

    def test_invalid_channel_entity_and_missing_event_are_rejected(self):
        with self.assertRaises(WebhookLedgerError):
            self.ledger.record_webhook_observation(dict(self.payload, channel="email"))
        with self.assertRaises(WebhookLedgerError):
            self.ledger.record_webhook_observation(dict(self.payload, entity_type="payment"))
        with self.assertRaises(WebhookLedgerError):
            self.ledger.record_webhook_observation({"channel": "telegram", "entity_type": "agent"})

    def test_oversized_fields_and_unknown_record_columns_are_rejected(self):
        with self.assertRaises(WebhookLedgerError):
            self.ledger.record_webhook_observation(dict(self.payload, actor_handle="x" * 501))
        with self.assertRaises(WebhookLedgerError):
            self.ledger.record_webhook_observation(dict(self.payload, record={"unauthorized_column": "x"}))

    def test_non_object_record_is_rejected(self):
        with self.assertRaises(WebhookLedgerError):
            self.ledger.record_webhook_observation(dict(self.payload, record="bad"))

    def test_authorization_fails_closed_without_configured_secret(self):
        _, record = self.ledger.record_webhook_observation(self.payload)
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaisesRegex(WebhookLedgerError, "disabled"):
                self.ledger.authorize_conversion(record["idempotency_key"], verifier_actor="owner", authorization_token="anything")

    def test_authorization_rejects_wrong_secret(self):
        _, record = self.ledger.record_webhook_observation(self.payload)
        with patch.dict(os.environ, {"SSG_CONVERSION_AUTH_TOKEN": "correct-secret", "SSG_CONVERSION_VERIFIERS": "human-owner,authorized-operator"}):
            with self.assertRaisesRegex(WebhookLedgerError, "rejected"):
                self.ledger.authorize_conversion(record["idempotency_key"], verifier_actor="owner", authorization_token="wrong-secret")

    def test_authorization_promotes_only_with_secret_and_updates_event_log(self):
        _, record = self.ledger.record_webhook_observation(self.payload)
        with patch.dict(os.environ, {"SSG_CONVERSION_AUTH_TOKEN": "correct-secret", "SSG_CONVERSION_VERIFIERS": "human-owner,authorized-operator"}):
            result = self.ledger.authorize_conversion(record["idempotency_key"], verifier_actor="human-owner", authorization_token="correct-secret")
        self.assertEqual(result["status"], "AUTHORIZED")
        self.assertTrue(result["verified_conversion"])
        self.assertEqual(self.ledger.tab_rows("Event_Log")[0][-1], "VERIFIED_CONVERSION")
        # Entity tab headers have no verification column; they remain schema-compatible.
        self.assertEqual(len(self.ledger.tab_rows("Bots_Agents")[0]), 13)

    def test_repeat_authorization_is_idempotent(self):
        _, record = self.ledger.record_webhook_observation(self.payload)
        with patch.dict(os.environ, {"SSG_CONVERSION_AUTH_TOKEN": "correct-secret", "SSG_CONVERSION_VERIFIERS": "owner,authorized-operator"}):
            self.ledger.authorize_conversion(record["idempotency_key"], verifier_actor="owner", authorization_token="correct-secret")
            second = self.ledger.authorize_conversion(record["idempotency_key"], verifier_actor="authorized-operator", authorization_token="correct-secret")
        self.assertEqual(second["status"], "ALREADY_VERIFIED")
        self.assertEqual(second["authorized_by"], "owner")

    def test_verifier_must_be_allowlisted(self):
        _, record = self.ledger.record_webhook_observation(self.payload)
        with patch.dict(os.environ, {"SSG_CONVERSION_AUTH_TOKEN": "correct-secret", "SSG_CONVERSION_VERIFIERS": "human-owner"}):
            with self.assertRaisesRegex(WebhookLedgerError, "allowlist"):
                self.ledger.authorize_conversion(record["idempotency_key"], verifier_actor="unlisted", authorization_token="correct-secret")

    def test_unknown_key_cannot_be_authorized(self):
        with patch.dict(os.environ, {"SSG_CONVERSION_AUTH_TOKEN": "correct-secret", "SSG_CONVERSION_VERIFIERS": "owner,authorized-operator"}):
            with self.assertRaisesRegex(WebhookLedgerError, "Unknown"):
                self.ledger.authorize_conversion("missing", verifier_actor="owner", authorization_token="correct-secret")

    def test_tab_counts_always_include_all_six_tabs(self):
        counts = self.ledger.tab_row_counts()
        self.assertEqual(set(counts), set(TAB_HEADERS))
        self.assertTrue(all(value == 0 for value in counts.values()))

    def test_global_counters_are_not_established(self):
        _, record = self.ledger.record_webhook_observation(self.payload)
        self.assertFalse(record["verified_conversion"])
        self.assertEqual(self.ledger.tab_row_counts()["Event_Log"], 1)


if __name__ == "__main__":
    unittest.main()
