from __future__ import annotations

import argparse
from contextlib import closing
import hashlib
import json
import os
import re
import secrets
import sqlite3
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable, Protocol

SCHEMA_VERSION = 2
MAX_SQLITE_INTEGER = (1 << 63) - 1
FENCE_TOKEN_RE = re.compile(r"^fence-([0-9a-f]{32}):ep([1-9][0-9]*)$")
TERMINAL_STATUSES = {"committed", "dlq_exhausted"}


class DurableIngestionError(RuntimeError):
    pass


class LeaseBusyError(DurableIngestionError):
    pass


class StaleFenceError(DurableIngestionError):
    pass


class InvalidEventError(DurableIngestionError):
    pass


def _reject_constant(value: str) -> None:
    raise InvalidEventError(f"non-finite JSON number is not permitted: {value}")


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise InvalidEventError(f"duplicate JSON object key: {key}")
        result[key] = value
    return result


def strict_json_loads(raw: str) -> Any:
    try:
        return json.loads(
            raw,
            object_pairs_hook=_unique_object,
            parse_constant=_reject_constant,
        )
    except InvalidEventError:
        raise
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise InvalidEventError(f"invalid JSON: {exc}") from exc


def canonical_json(value: Any) -> str:
    try:
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise InvalidEventError(f"event is not strict-JSON serializable: {exc}") from exc


def validate_event(event: Any) -> dict[str, Any]:
    if not isinstance(event, dict):
        raise InvalidEventError("each event must be a JSON object")
    source = event.get("source")
    event_id = event.get("event_id")
    if not isinstance(source, str) or not source.strip():
        raise InvalidEventError("event.source must be a non-empty string")
    if not isinstance(event_id, (str, int)) or isinstance(event_id, bool):
        raise InvalidEventError("event.event_id must be a non-empty string or integer")
    if not str(event_id).strip():
        raise InvalidEventError("event.event_id must be a non-empty string or integer")
    canonical_json(event)
    return event


def build_event_key(event: dict[str, Any]) -> str:
    validate_event(event)
    source = str(event["source"]).strip().lower()
    event_id = str(event["event_id"]).strip()
    digest = hashlib.sha256(f"{source}\0{event_id}".encode("utf-8")).hexdigest()
    return f"{source}:{digest}"


@dataclass(frozen=True)
class IngestionConfig:
    db_path: str | Path
    lease_ttl_seconds: float = 60.0
    busy_timeout_ms: int = 5000
    max_retries_before_dlq: int = 5

    def __post_init__(self) -> None:
        if self.lease_ttl_seconds <= 0:
            raise ValueError("lease_ttl_seconds must be positive")
        if self.busy_timeout_ms < 1:
            raise ValueError("busy_timeout_ms must be positive")
        if self.max_retries_before_dlq < 1:
            raise ValueError("max_retries_before_dlq must be positive")


@dataclass(frozen=True)
class RunSummary:
    received: int = 0
    committed: int = 0
    replay_skipped: int = 0
    retry_scheduled: int = 0
    dlq_exhausted: int = 0
    stale_fence_rejected: int = 0

    def to_dict(self) -> dict[str, int]:
        return asdict(self)


class FencedIdempotentSinkContract(Protocol):
    """Sink contract: atomically reject stale epochs and deduplicate event_key.

    Implementations MUST persist the highest accepted fence epoch for the
    protected resource and apply event_key idempotently in the same transaction
    as the business-side effect. A local test sink is not production proof.
    """

    def commit_once(
        self, event_key: str, payload: dict[str, Any],
        fencing_token: str, fence_epoch: int,
    ) -> None: ...


class DurableLedger:
    """SQLite WAL ledger with atomic leases, monotonic fencing and replay history."""

    def __init__(self, config: IngestionConfig | str | Path):
        self.config = config if isinstance(config, IngestionConfig) else IngestionConfig(config)
        self.path = Path(self.config.db_path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(
            str(self.path), timeout=self.config.busy_timeout_ms / 1000,
            isolation_level=None,
        )
        conn.row_factory = sqlite3.Row
        conn.execute(f"PRAGMA busy_timeout={int(self.config.busy_timeout_ms)}")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    @staticmethod
    def _epoch_is_valid(value: Any) -> bool:
        return (
            isinstance(value, int) and not isinstance(value, bool)
            and 0 <= value <= MAX_SQLITE_INTEGER
        )

    def _initialize(self) -> None:
        with closing(self._connect()) as conn:
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("BEGIN IMMEDIATE")
            try:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS ledger_meta (
                        key TEXT PRIMARY KEY,
                        value TEXT NOT NULL
                    )
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS lease_state (
                        lease_name TEXT PRIMARY KEY,
                        owner TEXT NOT NULL,
                        fencing_token TEXT NOT NULL,
                        fence_epoch INTEGER NOT NULL,
                        expires_at REAL NOT NULL,
                        updated_at REAL NOT NULL
                    )
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS event_quarantine (
                        quarantine_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        event_key TEXT,
                        quarantined_at REAL NOT NULL,
                        reason TEXT NOT NULL,
                        row_json TEXT NOT NULL
                    )
                """)
                existing = conn.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name='event_state'"
                ).fetchone()
                if not existing:
                    conn.execute("""
                        CREATE TABLE event_state (
                            event_key TEXT PRIMARY KEY,
                            status TEXT NOT NULL,
                            fencing_token TEXT,
                            fence_epoch INTEGER NOT NULL DEFAULT 0,
                            first_seen_ts REAL NOT NULL,
                            last_attempt_ts REAL NOT NULL,
                            retry_count INTEGER NOT NULL DEFAULT 0,
                            last_failure_reason TEXT,
                            replay_history_json TEXT NOT NULL DEFAULT '[]',
                            payload_json TEXT
                        )
                    """)
                else:
                    columns = {
                        row["name"] for row in conn.execute("PRAGMA table_info(event_state)")
                    }
                    additions = {
                        "fencing_token": "TEXT",
                        "fence_epoch": "INTEGER NOT NULL DEFAULT 0",
                        "first_seen_ts": "REAL NOT NULL DEFAULT 0",
                        "last_attempt_ts": "REAL NOT NULL DEFAULT 0",
                        "retry_count": "INTEGER NOT NULL DEFAULT 0",
                        "last_failure_reason": "TEXT",
                        "replay_history_json": "TEXT NOT NULL DEFAULT '[]'",
                        "payload_json": "TEXT",
                        "status": "TEXT NOT NULL DEFAULT 'pending'",
                    }
                    for name, declaration in additions.items():
                        if name not in columns:
                            conn.execute(f"ALTER TABLE event_state ADD COLUMN {name} {declaration}")
                rows = conn.execute("SELECT * FROM event_state").fetchall()
                for row in rows:
                    raw_epoch = row["fence_epoch"]
                    normalized_epoch = raw_epoch
                    if (
                        isinstance(raw_epoch, str)
                        and len(raw_epoch) <= 19
                        and re.fullmatch(r"(?:0|[1-9][0-9]*)", raw_epoch)
                    ):
                        normalized_epoch = int(raw_epoch)
                    if self._epoch_is_valid(normalized_epoch):
                        if normalized_epoch != raw_epoch:
                            conn.execute(
                                "UPDATE event_state SET fence_epoch=? WHERE event_key=?",
                                (normalized_epoch, row["event_key"]),
                            )
                    else:
                        row_data = {key: row[key] for key in row.keys()}
                        conn.execute(
                            "INSERT INTO event_quarantine(event_key,quarantined_at,reason,row_json) VALUES(?,?,?,?)",
                            (
                                row["event_key"], time.time(),
                                "legacy fence_epoch is not a SQLite signed-64-bit non-negative integer",
                                json.dumps(row_data, sort_keys=True, default=str),
                            ),
                        )
                        conn.execute("DELETE FROM event_state WHERE event_key=?", (row["event_key"],))
                conn.execute(
                    "INSERT INTO ledger_meta(key,value) VALUES('schema_version',?) "
                    "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                    (str(SCHEMA_VERSION),),
                )
                conn.execute(f"PRAGMA user_version={SCHEMA_VERSION}")
                conn.commit()
            except Exception:
                conn.rollback()
                raise

    @staticmethod
    def _parse_fence(token: str) -> tuple[str, int]:
        match = FENCE_TOKEN_RE.fullmatch(token or "")
        if not match:
            raise StaleFenceError("malformed fencing token")
        epoch_text = match.group(2)
        if len(epoch_text) > 19:
            raise StaleFenceError("fencing epoch exceeds SQLite signed-64-bit range")
        epoch = int(epoch_text)
        if epoch > MAX_SQLITE_INTEGER:
            raise StaleFenceError("fencing epoch exceeds SQLite signed-64-bit range")
        return match.group(1), epoch

    def acquire_or_reclaim(
        self, owner: str, ttl_seconds: float | None = None, now: float | None = None,
    ) -> tuple[str, int]:
        if not isinstance(owner, str) or not owner.strip():
            raise ValueError("owner must be a non-empty string")
        ttl = float(ttl_seconds if ttl_seconds is not None else self.config.lease_ttl_seconds)
        if ttl <= 0:
            raise ValueError("ttl_seconds must be positive")
        now_value = time.time() if now is None else float(now)
        with closing(self._connect()) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                row = conn.execute(
                    "SELECT * FROM lease_state WHERE lease_name='ingestion'"
                ).fetchone()
                if row and row["expires_at"] > now_value:
                    if row["owner"] != owner:
                        raise LeaseBusyError("an unexpired ingestion lease is held by another owner")
                    conn.execute(
                        "UPDATE lease_state SET expires_at=?,updated_at=? WHERE lease_name='ingestion'",
                        (now_value + ttl, now_value),
                    )
                    conn.commit()
                    return row["fencing_token"], int(row["fence_epoch"])
                previous_epoch = int(row["fence_epoch"]) if row else 0
                next_epoch = previous_epoch + 1
                if next_epoch > MAX_SQLITE_INTEGER:
                    raise DurableIngestionError("fencing epoch exhausted SQLite signed-64-bit range")
                token = f"fence-{secrets.token_hex(16)}:ep{next_epoch}"
                conn.execute("""
                    INSERT INTO lease_state(lease_name,owner,fencing_token,fence_epoch,expires_at,updated_at)
                    VALUES('ingestion',?,?,?,?,?)
                    ON CONFLICT(lease_name) DO UPDATE SET
                        owner=excluded.owner,
                        fencing_token=excluded.fencing_token,
                        fence_epoch=excluded.fence_epoch,
                        expires_at=excluded.expires_at,
                        updated_at=excluded.updated_at
                """, (owner, token, next_epoch, now_value + ttl, now_value))
                conn.commit()
                return token, next_epoch
            except Exception:
                conn.rollback()
                raise

    def _assert_current_lease(
        self, conn: sqlite3.Connection, token: str, now: float | None = None,
    ) -> tuple[str, int]:
        _, epoch = self._parse_fence(token)
        row = conn.execute(
            "SELECT owner,fencing_token,fence_epoch,expires_at FROM lease_state WHERE lease_name='ingestion'"
        ).fetchone()
        now_value = time.time() if now is None else float(now)
        if (
            row is None or row["fencing_token"] != token
            or int(row["fence_epoch"]) != epoch or row["expires_at"] <= now_value
        ):
            raise StaleFenceError("stale, expired, or superseded fencing token")
        return str(row["owner"]), epoch

    def assert_lease_owner(self, owner: str, token: str) -> None:
        with closing(self._connect()) as conn:
            actual_owner, _ = self._assert_current_lease(conn, token)
            if actual_owner != owner:
                raise StaleFenceError("worker owner does not match the current lease owner")

    def begin_event(
        self, event_key: str, payload: dict[str, Any], token: str, now: float | None = None,
    ) -> bool:
        now_value = time.time() if now is None else float(now)
        payload_json = canonical_json(payload)
        with closing(self._connect()) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                self._assert_current_lease(conn, token, now_value)
                _, epoch = self._parse_fence(token)
                row = conn.execute(
                    "SELECT * FROM event_state WHERE event_key=?", (event_key,)
                ).fetchone()
                if row and row["status"] in TERMINAL_STATUSES:
                    history = strict_json_loads(row["replay_history_json"] or "[]")
                    history.append({"at": now_value, "token": token, "result": "terminal_replay"})
                    conn.execute(
                        "UPDATE event_state SET replay_history_json=? WHERE event_key=?",
                        (canonical_json(history[-100:]), event_key),
                    )
                    conn.commit()
                    return False
                if row and row["status"] == "in_flight" and row["fencing_token"] == token:
                    conn.commit()
                    return False
                if row:
                    history = strict_json_loads(row["replay_history_json"] or "[]")
                    history.append({"at": now_value, "token": token, "result": "reclaimed"})
                    conn.execute("""
                        UPDATE event_state SET status='in_flight',fencing_token=?,fence_epoch=?,
                            last_attempt_ts=?,last_failure_reason=NULL,payload_json=?,replay_history_json=?
                        WHERE event_key=?
                    """, (token, epoch, now_value, payload_json, canonical_json(history[-100:]), event_key))
                else:
                    conn.execute("""
                        INSERT INTO event_state(
                            event_key,status,fencing_token,fence_epoch,first_seen_ts,last_attempt_ts,
                            retry_count,last_failure_reason,replay_history_json,payload_json
                        ) VALUES(?,'in_flight',?,?,?, ?,0,NULL,'[]',?)
                    """, (event_key, token, epoch, now_value, now_value, payload_json))
                conn.commit()
                return True
            except Exception:
                conn.rollback()
                raise

    def mark_committed(self, event_key: str, token: str, now: float | None = None) -> None:
        now_value = time.time() if now is None else float(now)
        with closing(self._connect()) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                self._assert_current_lease(conn, token, now_value)
                _, epoch = self._parse_fence(token)
                cur = conn.execute("""
                    UPDATE event_state SET status='committed',last_attempt_ts=?,last_failure_reason=NULL
                    WHERE event_key=? AND status='in_flight' AND fencing_token=? AND fence_epoch=?
                """, (now_value, event_key, token, epoch))
                if cur.rowcount != 1:
                    raise StaleFenceError("event is no longer in-flight under this fencing token")
                conn.commit()
            except Exception:
                conn.rollback()
                raise

    def record_failure_and_retry(
        self, event_key: str, token: str, reason: str, now: float | None = None,
    ) -> str:
        now_value = time.time() if now is None else float(now)
        with closing(self._connect()) as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                self._assert_current_lease(conn, token, now_value)
                _, epoch = self._parse_fence(token)
                row = conn.execute(
                    "SELECT retry_count FROM event_state WHERE event_key=? AND status='in_flight' "
                    "AND fencing_token=? AND fence_epoch=?",
                    (event_key, token, epoch),
                ).fetchone()
                if row is None:
                    raise StaleFenceError("cannot record failure for an event not owned by this fence")
                retry_count = int(row["retry_count"]) + 1
                status = (
                    "dlq_exhausted"
                    if retry_count >= self.config.max_retries_before_dlq else "retry"
                )
                conn.execute("""
                    UPDATE event_state SET status=?,retry_count=?,last_failure_reason=?,last_attempt_ts=?
                    WHERE event_key=? AND fencing_token=? AND fence_epoch=?
                """, (status, retry_count, str(reason)[:2000], now_value, event_key, token, epoch))
                conn.commit()
                return status
            except Exception:
                conn.rollback()
                raise

    def snapshot(self) -> dict[str, int]:
        with closing(self._connect()) as conn:
            rows = conn.execute("SELECT status,COUNT(*) AS n FROM event_state GROUP BY status").fetchall()
            result = {str(row["status"]): int(row["n"]) for row in rows}
            result["quarantined"] = int(conn.execute(
                "SELECT COUNT(*) FROM event_quarantine"
            ).fetchone()[0])
            result["schema_version"] = SCHEMA_VERSION
            return result


def process_batch(
    events: Iterable[dict[str, Any]], ledger: DurableLedger, sink: FencedIdempotentSinkContract,
    owner: str, token: str,
) -> RunSummary:
    ledger.assert_lease_owner(owner, token)
    prepared: list[tuple[str, dict[str, Any]]] = []
    for event in events:
        payload = validate_event(event)
        prepared.append((build_event_key(payload), payload))
    counts = dict(received=len(prepared), committed=0, replay_skipped=0,
                  retry_scheduled=0, dlq_exhausted=0, stale_fence_rejected=0)
    for event_key, payload in prepared:
        try:
            if not ledger.begin_event(event_key, payload, token):
                counts["replay_skipped"] += 1
                continue
            _, epoch = ledger._parse_fence(token)
            sink.commit_once(event_key, payload, token, epoch)
            ledger.mark_committed(event_key, token)
            counts["committed"] += 1
        except StaleFenceError:
            counts["stale_fence_rejected"] += 1
        except Exception as exc:
            try:
                outcome = ledger.record_failure_and_retry(event_key, token, str(exc))
                counts["dlq_exhausted" if outcome == "dlq_exhausted" else "retry_scheduled"] += 1
            except StaleFenceError:
                counts["stale_fence_rejected"] += 1
    return RunSummary(**counts)


def process_batch_file(
    path: str | Path, ledger: DurableLedger, sink: FencedIdempotentSinkContract,
    owner: str, token: str,
) -> RunSummary:
    raw = Path(path).read_text(encoding="utf-8")
    stripped = raw.strip()
    if not stripped:
        events: list[dict[str, Any]] = []
    elif stripped.startswith("["):
        parsed = strict_json_loads(stripped)
        if not isinstance(parsed, list):
            raise InvalidEventError("JSON batch file must contain an array")
        events = parsed
    else:
        events = [strict_json_loads(line) for line in stripped.splitlines() if line.strip()]
    return process_batch(events, ledger, sink, owner, token)


def inspect_runner_environment() -> dict[str, Any]:
    workers = os.getenv("SSG_WORKERS_ENABLED", "false").strip().lower()
    live = os.getenv("SSG_LIVE_EXECUTION_ENABLED", "false").strip().lower()
    spend_raw = os.getenv("SSG_MAX_SPEND_USD", "0.00").strip()
    if workers not in {"false", "0", "no", "off"}:
        raise DurableIngestionError("SSG_WORKERS_ENABLED must be false for guarded inspection")
    if live not in {"false", "0", "no", "off"}:
        raise DurableIngestionError("SSG_LIVE_EXECUTION_ENABLED must be false for guarded inspection")
    try:
        spend = float(spend_raw)
    except ValueError as exc:
        raise DurableIngestionError("SSG_MAX_SPEND_USD must be numeric") from exc
    if spend != 0.0:
        raise DurableIngestionError("SSG_MAX_SPEND_USD must equal 0.00")
    return {
        "status": "GUARDED_INSPECTION_READY",
        "workers_enabled": False,
        "live_execution_enabled": False,
        "spend_usd": 0.0,
        "schema_version": SCHEMA_VERSION,
        "global_verified_conversions": "NOT_ESTABLISHED",
        "note": "inspection only; no worker, network call, external sink, or production write",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Offline durable ingestion contract and ledger")
    parser.add_argument("--inspect-runner", action="store_true")
    args = parser.parse_args(argv)
    if not args.inspect_runner:
        parser.error("--inspect-runner is required; live execution is not implemented")
    try:
        print(json.dumps(inspect_runner_environment(), sort_keys=True))
        return 0
    except DurableIngestionError as exc:
        print(f"GUARDED_INSPECTION_BLOCKED: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
