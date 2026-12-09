from __future__ import annotations

import argparse
from contextlib import closing
import hashlib
import hmac
import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional, Sequence

ALLOWED_CHANNELS = frozenset({"telegram", "discord", "slack", "github_actions"})

TAB_HEADERS: dict[str, tuple[str, ...]] = {
    "Bots_Agents": ("record_id", "event_id", "bot_or_agent_id", "display_name", "platform", "role_or_scope", "status", "health_status", "last_heartbeat", "owner", "source_channel", "updated_at", "notes"),
    "Collaborations": ("record_id", "event_id", "collab_title", "partner_name", "partner_type", "department", "status", "priority", "owner", "source_channel", "contact_or_handle", "next_action", "updated_at", "notes"),
    "Network_Directory": ("record_id", "event_id", "entity_name", "entity_type", "primary_platform", "handle_or_url", "tags_or_skills", "intro_status", "owner", "source_channel", "last_contacted", "updated_at", "notes"),
    "Affiliates": ("record_id", "event_id", "affiliate_name", "handle_or_id", "program_or_offer", "referral_code_or_link", "status", "clicks_or_leads", "commission_or_payout", "payout_status", "owner", "source_channel", "updated_at", "notes"),
    "Jobs": ("record_id", "event_id", "job_title", "job_type", "department", "assignee", "status", "reward_or_budget", "due_date", "source_channel", "deliverable_link", "updated_at", "notes"),
    "Event_Log": ("event_id", "record_id", "domain", "source_channel", "actor", "action", "event_timestamp", "payload_hash", "result"),
}

ENTITY_TO_TAB = {
    "bot": "Bots_Agents", "agent": "Bots_Agents", "collaboration": "Collaborations",
    "directory": "Network_Directory", "affiliate": "Affiliates", "job": "Jobs", "event": "Event_Log",
}
RECORD_FIELDS = {
    "bot": {"bot_or_agent_id", "display_name", "platform", "role_or_scope", "status", "health_status", "last_heartbeat", "owner", "notes"},
    "agent": {"bot_or_agent_id", "display_name", "platform", "role_or_scope", "status", "health_status", "last_heartbeat", "owner", "notes"},
    "collaboration": {"collab_title", "partner_name", "partner_type", "department", "status", "priority", "owner", "contact_or_handle", "next_action", "notes"},
    "directory": {"entity_name", "entity_type", "primary_platform", "handle_or_url", "tags_or_skills", "intro_status", "owner", "last_contacted", "notes"},
    "affiliate": {"affiliate_name", "handle_or_id", "program_or_offer", "referral_code_or_link", "status", "clicks_or_leads", "commission_or_payout", "payout_status", "owner", "notes"},
    "job": {"job_title", "job_type", "department", "assignee", "status", "reward_or_budget", "due_date", "deliverable_link", "notes"},
    "event": set(),
}
MAX_FIELD_LENGTH = 500
MAX_EVENT_ID_LENGTH = 200


class WebhookLedgerError(ValueError):
    """Invalid webhook observation or ledger transition."""


def parse_strict_bool(value: object, *, default: bool = False) -> bool:
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        normalized = value.strip().lower()
        if normalized in {"true", "1"}:
            return True
        if normalized in {"false", "0", "no", ""}:
            return False
    if isinstance(value, int) and value in (0, 1):
        return bool(value)
    raise WebhookLedgerError("Ambiguous verified_conversion value")


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")


def _required_text(payload: dict[str, Any], key: str, max_length: int = MAX_FIELD_LENGTH) -> str:
    value = payload.get(key)
    if not isinstance(value, str):
        raise WebhookLedgerError(f"{key} must be a string")
    value = value.strip()
    if not value:
        raise WebhookLedgerError(f"{key} is required")
    if len(value) > max_length:
        raise WebhookLedgerError(f"{key} exceeds {max_length} characters")
    return value


def _optional_text(value: object, field: str) -> str:
    if value is None:
        return ""
    if isinstance(value, bool) or not isinstance(value, (str, int, float)):
        raise WebhookLedgerError(f"record.{field} must be a scalar string or number")
    rendered = str(value).strip()
    if len(rendered) > MAX_FIELD_LENGTH:
        raise WebhookLedgerError(f"record.{field} exceeds {MAX_FIELD_LENGTH} characters")
    return rendered


def compute_canonical_idempotency_key(channel: str, external_event_id: str, entity_type: str) -> str:
    canonical = json.dumps([channel, external_event_id, entity_type], ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _ordered_row(tab: str, values: dict[str, object]) -> list[object]:
    headers = TAB_HEADERS[tab]
    unknown = set(values) - set(headers)
    if unknown:
        raise WebhookLedgerError(f"Internal row mapping contains unknown columns for {tab}: {sorted(unknown)}")
    return [values.get(header, "") for header in headers]


class DurableSixTabLedger:
    """SQLite-backed local ledger. It never connects to or writes Google Sheets."""

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=15.0, isolation_level=None)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA busy_timeout=15000")
        return conn

    def _initialize(self) -> None:
        with closing(self._connect()) as conn:
            conn.executescript("""
                BEGIN IMMEDIATE;
                CREATE TABLE IF NOT EXISTS ledger_observations (
                    idempotency_key TEXT PRIMARY KEY,
                    channel TEXT NOT NULL,
                    entity_type TEXT NOT NULL,
                    target_tab TEXT NOT NULL,
                    external_event_id TEXT NOT NULL,
                    actor_handle TEXT NOT NULL,
                    timestamp_iso TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    payload_hash TEXT NOT NULL,
                    verification_status TEXT NOT NULL,
                    verified_conversion INTEGER NOT NULL DEFAULT 0 CHECK (verified_conversion IN (0,1)),
                    authorized_by TEXT,
                    created_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS ledger_tab_rows (
                    tab_name TEXT NOT NULL,
                    idempotency_key TEXT NOT NULL,
                    row_json TEXT NOT NULL,
                    PRIMARY KEY (tab_name, idempotency_key),
                    FOREIGN KEY (idempotency_key) REFERENCES ledger_observations(idempotency_key)
                );
                CREATE TABLE IF NOT EXISTS ledger_duplicate_deliveries (
                    delivery_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    idempotency_key TEXT NOT NULL,
                    received_at TEXT NOT NULL,
                    incoming_payload_hash TEXT NOT NULL,
                    incoming_actor TEXT NOT NULL,
                    payload_conflict INTEGER NOT NULL CHECK (payload_conflict IN (0,1)),
                    FOREIGN KEY (idempotency_key) REFERENCES ledger_observations(idempotency_key)
                );
                CREATE TABLE IF NOT EXISTS conversion_authorizations (
                    authorization_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    idempotency_key TEXT NOT NULL,
                    verifier_actor TEXT NOT NULL,
                    authorized_at TEXT NOT NULL,
                    FOREIGN KEY (idempotency_key) REFERENCES ledger_observations(idempotency_key)
                );
                COMMIT;
            """)

    def _normalize_payload(self, payload: object) -> dict[str, Any]:
        if not isinstance(payload, dict):
            raise WebhookLedgerError("Payload must be a JSON object")
        channel = _required_text(payload, "channel", 32).lower()
        if channel not in ALLOWED_CHANNELS:
            raise WebhookLedgerError(f"Unsupported channel: {channel}")
        entity_type = str(payload.get("entity_type", "event")).strip().lower()
        if entity_type not in ENTITY_TO_TAB:
            raise WebhookLedgerError(f"Unsupported entity_type: {entity_type}")
        external_event_id = _required_text(payload, "external_event_id", MAX_EVENT_ID_LENGTH)
        actor = payload.get("actor_handle", "unknown_actor")
        if not isinstance(actor, str):
            raise WebhookLedgerError("actor_handle must be a string")
        actor = actor.strip() or "unknown_actor"
        if len(actor) > MAX_FIELD_LENGTH:
            raise WebhookLedgerError("actor_handle exceeds maximum length")
        timestamp = payload.get("timestamp_iso") or _now_iso()
        if not isinstance(timestamp, str) or len(timestamp) > 64:
            raise WebhookLedgerError("timestamp_iso must be a string of at most 64 characters")
        summary = payload.get("summary", "")
        if not isinstance(summary, str) or len(summary) > MAX_FIELD_LENGTH:
            raise WebhookLedgerError("summary must be a string of at most 500 characters")
        # Parse strictly to reject ambiguous values, but never honor sender-supplied True.
        parse_strict_bool(payload.get("verified_conversion"), default=False)
        record = payload.get("record", {})
        if not isinstance(record, dict):
            raise WebhookLedgerError("record must be a JSON object")
        allowed_fields = RECORD_FIELDS[entity_type]
        unknown = set(record) - allowed_fields
        if unknown:
            raise WebhookLedgerError(f"Unsupported record fields for {entity_type}: {sorted(unknown)}")
        clean_record = {field: _optional_text(value, field) for field, value in record.items()}
        return {
            "channel": channel,
            "entity_type": entity_type,
            "external_event_id": external_event_id,
            "actor_handle": actor,
            "timestamp_iso": timestamp,
            "summary": summary.strip(),
            "record": clean_record,
        }

    def _build_rows(self, normalized: dict[str, Any], key: str, payload_hash: str) -> dict[str, list[object]]:
        channel = normalized["channel"]
        entity_type = normalized["entity_type"]
        external_id = normalized["external_event_id"]
        actor = normalized["actor_handle"]
        timestamp = normalized["timestamp_iso"]
        data = dict(normalized["record"])
        target_tab = ENTITY_TO_TAB[entity_type]
        event_row = _ordered_row("Event_Log", {
            "event_id": external_id,
            "record_id": key,
            "domain": "agent_network",
            "source_channel": channel,
            "actor": actor,
            "action": "OBSERVATION_RECORDED",
            "event_timestamp": timestamp,
            "payload_hash": payload_hash,
            "result": "UNVERIFIED_OBSERVATION",
        })
        rows = {"Event_Log": event_row}
        if target_tab != "Event_Log":
            data.update({"record_id": key, "event_id": external_id, "source_channel": channel, "updated_at": timestamp})
            data.setdefault("owner", actor) if "owner" in TAB_HEADERS[target_tab] else None
            rows[target_tab] = _ordered_row(target_tab, data)
        return rows

    def record_webhook_observation(self, payload: object) -> tuple[str, dict[str, Any]]:
        normalized = self._normalize_payload(payload)
        channel = normalized["channel"]
        entity_type = normalized["entity_type"]
        target_tab = ENTITY_TO_TAB[entity_type]
        external_id = normalized["external_event_id"]
        actor = normalized["actor_handle"]
        key = compute_canonical_idempotency_key(channel, external_id, entity_type)
        canonical_payload = json.dumps(normalized, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        payload_hash = hashlib.sha256(canonical_payload.encode("utf-8")).hexdigest()
        rows = self._build_rows(normalized, key, payload_hash)
        with closing(self._connect()) as conn:
            conn.execute("BEGIN IMMEDIATE")
            existing = conn.execute("SELECT * FROM ledger_observations WHERE idempotency_key=?", (key,)).fetchone()
            if existing is not None:
                conflict = existing["payload_hash"] != payload_hash
                conn.execute(
                    "INSERT INTO ledger_duplicate_deliveries(idempotency_key,received_at,incoming_payload_hash,incoming_actor,payload_conflict) VALUES(?,?,?,?,?)",
                    (key, _now_iso(), payload_hash, actor, int(conflict)),
                )
                conn.execute("COMMIT")
                return ("DUPLICATE_CONFLICT" if conflict else "DUPLICATE_SKIPPED"), self._row_to_record(existing)
            conn.execute(
                """INSERT INTO ledger_observations(
                    idempotency_key,channel,entity_type,target_tab,external_event_id,actor_handle,
                    timestamp_iso,summary,payload_hash,verification_status,verified_conversion,authorized_by,created_at
                ) VALUES(?,?,?,?,?,?,?,?,?,'UNVERIFIED_OBSERVATION',0,NULL,?)""",
                (key, channel, entity_type, target_tab, external_id, actor, normalized["timestamp_iso"], normalized["summary"], payload_hash, _now_iso()),
            )
            for tab, row in rows.items():
                conn.execute("INSERT INTO ledger_tab_rows(tab_name,idempotency_key,row_json) VALUES(?,?,?)", (tab, key, json.dumps(row, ensure_ascii=False)))
            conn.execute("COMMIT")
        with closing(self._connect()) as conn:
            stored = conn.execute("SELECT * FROM ledger_observations WHERE idempotency_key=?", (key,)).fetchone()
        return "OBSERVATION_RECORDED", self._row_to_record(stored)

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "idempotency_key": row["idempotency_key"],
            "channel": row["channel"],
            "entity_type": row["entity_type"],
            "target_tab": row["target_tab"],
            "external_event_id": row["external_event_id"],
            "actor_handle": row["actor_handle"],
            "timestamp_iso": row["timestamp_iso"],
            "summary": row["summary"],
            "payload_hash": row["payload_hash"],
            "verification_status": row["verification_status"],
            "verified_conversion": bool(row["verified_conversion"]),
            "authorized_by": row["authorized_by"],
        }

    def authorize_conversion(self, idempotency_key: str, *, verifier_actor: str, authorization_token: Optional[str] = None) -> dict[str, Any]:
        key = str(idempotency_key or "").strip()
        actor = str(verifier_actor or "").strip()
        configured_secret = os.environ.get("SSG_CONVERSION_AUTH_TOKEN", "")
        supplied_secret = authorization_token if authorization_token is not None else ""
        allowed_verifiers = {item.strip() for item in os.environ.get("SSG_CONVERSION_VERIFIERS", "").split(",") if item.strip()}
        if not configured_secret or not allowed_verifiers:
            raise WebhookLedgerError("Conversion authorization is disabled: authorization secret and verifier allowlist must both be configured")
        if not key or not actor or len(actor) > MAX_FIELD_LENGTH:
            raise WebhookLedgerError("idempotency_key and a valid verifier_actor are required")
        if not isinstance(supplied_secret, str) or not hmac.compare_digest(configured_secret, supplied_secret):
            raise WebhookLedgerError("Conversion authorization token rejected")
        if actor not in allowed_verifiers:
            raise WebhookLedgerError("Verifier actor is not in the configured authorization allowlist")
        with closing(self._connect()) as conn:
            conn.execute("BEGIN IMMEDIATE")
            existing = conn.execute("SELECT verification_status,authorized_by FROM ledger_observations WHERE idempotency_key=?", (key,)).fetchone()
            if existing is None:
                raise WebhookLedgerError("Unknown idempotency_key")
            if existing["verification_status"] == "VERIFIED_CONVERSION":
                conn.execute("COMMIT")
                return {"idempotency_key": key, "verification_status": "VERIFIED_CONVERSION", "verified_conversion": True, "authorized_by": existing["authorized_by"], "status": "ALREADY_VERIFIED", "global_verified_conversions": "NOT_ESTABLISHED"}
            conn.execute("UPDATE ledger_observations SET verification_status='VERIFIED_CONVERSION',verified_conversion=1,authorized_by=? WHERE idempotency_key=?", (actor, key))
            conn.execute("INSERT INTO conversion_authorizations(idempotency_key,verifier_actor,authorized_at) VALUES(?,?,?)", (key, actor, _now_iso()))
            event_row = conn.execute("SELECT row_json FROM ledger_tab_rows WHERE tab_name='Event_Log' AND idempotency_key=?", (key,)).fetchone()
            if event_row is None:
                raise WebhookLedgerError("Event_Log projection missing; authorization rolled back")
            values = json.loads(event_row["row_json"])
            values[-1] = "VERIFIED_CONVERSION"
            conn.execute("UPDATE ledger_tab_rows SET row_json=? WHERE tab_name='Event_Log' AND idempotency_key=?", (json.dumps(values, ensure_ascii=False), key))
            conn.execute("COMMIT")
        return {"idempotency_key": key, "verification_status": "VERIFIED_CONVERSION", "verified_conversion": True, "authorized_by": actor, "status": "AUTHORIZED", "global_verified_conversions": "NOT_ESTABLISHED", "global_verified_cycles": 0, "global_counter_status": "NOT_ESTABLISHED"}

    def tab_rows(self, tab_name: str) -> list[list[object]]:
        if tab_name not in TAB_HEADERS:
            raise WebhookLedgerError(f"Unknown tab: {tab_name}")
        with closing(self._connect()) as conn:
            rows = conn.execute("SELECT row_json FROM ledger_tab_rows WHERE tab_name=? ORDER BY rowid", (tab_name,)).fetchall()
        return [json.loads(row["row_json"]) for row in rows]

    def tab_row_counts(self) -> dict[str, int]:
        counts = {tab: 0 for tab in TAB_HEADERS}
        with closing(self._connect()) as conn:
            rows = conn.execute("SELECT tab_name,COUNT(*) AS count FROM ledger_tab_rows GROUP BY tab_name").fetchall()
        for row in rows:
            if row["tab_name"] in counts:
                counts[row["tab_name"]] = int(row["count"])
        return counts

    def duplicate_delivery_count(self) -> int:
        with closing(self._connect()) as conn:
            row = conn.execute("SELECT COUNT(*) AS count FROM ledger_duplicate_deliveries").fetchone()
        return int(row["count"])


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Track B durable local six-tab observation ledger (no Google Sheets writes)")
    parser.add_argument("--db-path", type=Path, required=True)
    parser.add_argument("--payload-file", type=Path, required=True)
    args = parser.parse_args(argv)
    payloads = json.loads(args.payload_file.read_text(encoding="utf-8"))
    if not isinstance(payloads, list):
        raise WebhookLedgerError("payload-file must contain a JSON array")
    ledger = DurableSixTabLedger(args.db_path)
    results = [dict(status=status, record=record) for status, record in (ledger.record_webhook_observation(payload) for payload in payloads)]
    print(json.dumps({
        "spend_usd": 0.0,
        "tab_row_counts": ledger.tab_row_counts(),
        "duplicate_delivery_count": ledger.duplicate_delivery_count(),
        "global_verified_cycles": 0,
        "global_verified_cycles_status": "NOT_ESTABLISHED",
        "global_verified_conversions": "NOT_ESTABLISHED",
        "google_sheets_writes_performed": False,
        "results": results,
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
