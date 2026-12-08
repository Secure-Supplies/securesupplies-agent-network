"""Local-only copy validation and dry-run task staging for the agent network."""
from __future__ import annotations
import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

BANNED_COPY = (
    "electro" + "lysis",
    "h2" + " gas",
    "hydrogen" + " gas",
    "gas to the " + "engine",
    "bub" + "bler",
    "whop" + ".com",
)
LINKEDIN_RESTRICTED = "stanley" + " meyer"
REQUIRED_HARDWARE_URL = "https://hardware.securesupplies.us"
HARDWARE_REQUIRED_TYPES = {"social_post", "youtube_description", "book_description"}

def validate_copy(platform: str, text: str, content_type: str = "internal_note") -> list[str]:
    errors: list[str] = []
    lowered = text.casefold()
    for term in BANNED_COPY:
        if term in lowered:
            errors.append("PROHIBITED_COPY_TERM")
    if platform.casefold() == "linkedin" and LINKEDIN_RESTRICTED in lowered:
        errors.append("LINKEDIN_COPY_RESTRICTED_TERM")
    if "whop" + ".com" in lowered:
        errors.append("RESTRICTED_STOREFRONT_REFERENCE")
    if content_type.casefold() in HARDWARE_REQUIRED_TYPES and REQUIRED_HARDWARE_URL not in text:
        errors.append("REQUIRED_HARDWARE_LINK_MISSING")
    return sorted(set(errors))

def stage_task(*, platform: str, account_label: str, agent_id: str, owner_name: str, text: str,
               content_type: str = "internal_note", dry_run: bool = True,
               queue_path: Path | None = None) -> dict[str, Any]:
    """Persist a local dry-run record only. Sending/publishing is not implemented."""
    if dry_run is not True:
        raise ValueError("LIVE_EXECUTION_DISABLED: dry_run must be true")
    for field_name, value in (("platform", platform), ("account_label", account_label),
                              ("agent_id", agent_id), ("owner_name", owner_name), ("text", text)):
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"INVALID_REQUIRED_FIELD: {field_name}")
    errors = validate_copy(platform, text, content_type)
    if errors:
        raise ValueError("COPY_VALIDATION_FAILED:" + ",".join(errors))
    now = datetime.now(timezone.utc)
    day_key = now.strftime("%Y-%m-%d")
    dedupe_source = "\x1f".join((day_key, platform.casefold(), account_label.casefold(), text))
    dedupe_hash = hashlib.sha256(dedupe_source.encode("utf-8")).hexdigest()
    payload = {
        "created_at": now.isoformat(), "day_key": day_key, "platform": platform,
        "account_label": account_label, "agent_id": agent_id, "owner_name": owner_name,
        "content_type": content_type, "dry_run": True, "status": "STAGED_DRY_RUN",
        "dedupe_hash": dedupe_hash, "text": text,
    }
    path = queue_path or (Path.home() / ".ssg_agent_network" / "staged_tasks.sqlite3")
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path, timeout=10) as db:
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("""
            CREATE TABLE IF NOT EXISTS staged_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                dedupe_hash TEXT NOT NULL UNIQUE,
                day_key TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status = 'STAGED_DRY_RUN'),
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        db.execute("BEGIN IMMEDIATE")
        cursor = db.execute("""
            INSERT OR IGNORE INTO staged_tasks
                (dedupe_hash, day_key, status, payload_json, created_at)
            VALUES (?, ?, 'STAGED_DRY_RUN', ?, ?)
        """, (dedupe_hash, day_key, json.dumps(payload, sort_keys=True), now.isoformat()))
        if cursor.rowcount == 0:
            return {"status": "SKIPPED_DUPLICATE_SAME_DAY", "dedupe_hash": dedupe_hash}
    return payload
