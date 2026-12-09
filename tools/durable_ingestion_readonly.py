"""Read-only SQLite inspection for the durable ingestion ledger.

This module never initializes, migrates, or writes the ledger database.
"""
from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any

from scripts.durable_ingestion_spec import inspect_runner_environment


class ReadOnlyInspectionError(RuntimeError):
    """Raised when a ledger cannot be inspected without side effects."""


class ReadOnlyLedgerInspector:
    REQUIRED_TABLES = {"ledger_meta", "lease_state", "event_state", "event_quarantine"}

    def __init__(self, db_path: str | Path):
        self.path = Path(db_path).expanduser().resolve()
        if not self.path.is_file():
            raise ReadOnlyInspectionError("ledger database does not exist; inspection will not initialize it")

    def _connect(self) -> sqlite3.Connection:
        uri = self.path.as_uri() + "?mode=ro"
        try:
            conn = sqlite3.connect(uri, uri=True, timeout=2.0)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA query_only=ON")
            return conn
        except sqlite3.Error as exc:
            raise ReadOnlyInspectionError(f"unable to open ledger read-only: {exc}") from exc

    def _check_schema(self, conn: sqlite3.Connection) -> None:
        names = {row[0] for row in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )}
        missing = sorted(self.REQUIRED_TABLES - names)
        if missing:
            raise ReadOnlyInspectionError("ledger schema incomplete; missing tables: " + ", ".join(missing))

    @staticmethod
    def _counts(conn: sqlite3.Connection) -> dict[str, Any]:
        counts = {str(row["status"]): int(row["n"]) for row in conn.execute(
            "SELECT status, COUNT(*) AS n FROM event_state GROUP BY status"
        )}
        counts["quarantined"] = int(conn.execute(
            "SELECT COUNT(*) FROM event_quarantine"
        ).fetchone()[0])
        return counts

    def checkpoint_state(self) -> dict[str, Any]:
        with closing(self._connect()) as conn:
            self._check_schema(conn)
            meta = dict(conn.execute("SELECT key,value FROM ledger_meta").fetchall())
            counts = self._counts(conn)
            latest = conn.execute("SELECT MAX(last_attempt_ts) FROM event_state").fetchone()[0]
            return {
                "status": "READ_ONLY_INSPECTION",
                "schema_version": meta.get("schema_version"),
                "event_status_counts": counts,
                "latest_event_attempt_at": latest,
                "checkpoint_semantics": "derived read-only summary; no separate checkpoint table exists",
            }

    def lease_state(self) -> dict[str, Any]:
        with closing(self._connect()) as conn:
            self._check_schema(conn)
            row = conn.execute(
                "SELECT owner,fence_epoch,expires_at,updated_at,fencing_token "
                "FROM lease_state WHERE lease_name='ingestion'"
            ).fetchone()
            if row is None:
                return {"status": "NO_LEASE", "lease_name": "ingestion"}
            return {
                "status": "LEASE_PRESENT",
                "lease_name": "ingestion",
                "owner": row["owner"],
                "fence_epoch": int(row["fence_epoch"]),
                "expires_at": row["expires_at"],
                "updated_at": row["updated_at"],
                "fencing_token_present": bool(row["fencing_token"]),
                "fencing_token": "REDACTED",
            }

    def counts(self) -> dict[str, Any]:
        with closing(self._connect()) as conn:
            self._check_schema(conn)
            return {"status": "READ_ONLY_INSPECTION", **self._counts(conn)}

    def idempotency_status(self, event_key: str) -> dict[str, Any]:
        if not isinstance(event_key, str) or not event_key.strip() or len(event_key) > 512:
            raise ReadOnlyInspectionError("event_key must be a non-empty string of at most 512 characters")
        with closing(self._connect()) as conn:
            self._check_schema(conn)
            row = conn.execute(
                "SELECT status,retry_count,fence_epoch,replay_history_json "
                "FROM event_state WHERE event_key=?", (event_key.strip(),)
            ).fetchone()
            if row is None:
                return {"status": "NOT_FOUND", "event_key": event_key.strip(), "is_terminal": False}
            try:
                history = json.loads(row["replay_history_json"] or "[]")
                replay_count = len(history) if isinstance(history, list) else 0
            except (TypeError, ValueError):
                replay_count = None
            status = str(row["status"])
            return {
                "status": status,
                "event_key": event_key.strip(),
                "retry_count": int(row["retry_count"]),
                "fence_epoch": int(row["fence_epoch"]),
                "replay_count": replay_count,
                "is_terminal": status in {"committed", "dlq_exhausted"},
            }


def read_only_capability_status() -> dict[str, Any]:
    """Fail closed unless workers, live execution, and spend are all disabled."""
    status = inspect_runner_environment()
    return {
        **status,
        "role": "READ_ONLY_INSPECTOR",
        "mutations_available": False,
        "live_sinks_available": False,
        "global_verified_cycles": 0,
        "global_verified_cycles_status": "NOT_ESTABLISHED",
        "global_verified_conversions": "NOT_ESTABLISHED",
    }
