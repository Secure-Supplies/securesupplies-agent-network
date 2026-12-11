"""Validate and normalize a GitHub traffic-clones export.

This script performs no network access and reads no credentials. Feed it
the JSON returned by GET /repos/{owner}/{repo}/traffic/clones (or a saved
export of the same shape) and it writes a dated, schema-versioned snapshot.
Invalid shapes fail closed instead of being silently coerced.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

REPO_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
MAX_DAILY_ENTRIES = 31


class SnapshotError(ValueError):
    pass


def _count(value: object, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise SnapshotError(f"{field} must be an integer")
    if value < 0:
        raise SnapshotError(f"{field} must not be negative")
    return value


def _timestamp(value: object, field: str) -> datetime:
    if not isinstance(value, str) or not value.endswith("Z"):
        raise SnapshotError(f"{field} must be an ISO 8601 UTC timestamp ending in Z")
    try:
        parsed = datetime.fromisoformat(value[:-1] + "+00:00")
    except ValueError as exc:
        raise SnapshotError(f"{field} is not a valid timestamp: {value!r}") from exc
    return parsed.astimezone(timezone.utc)


def normalize(payload: object, repository: str, captured_at: str) -> dict:
    if not REPO_RE.match(repository):
        raise SnapshotError("repository must look like owner/name")
    captured = _timestamp(captured_at, "captured_at")
    if not isinstance(payload, dict):
        raise SnapshotError("payload must be a JSON object")
    unknown = set(payload) - {"count", "uniques", "clones"}
    if unknown:
        raise SnapshotError(f"unexpected payload fields: {sorted(unknown)}")
    total = _count(payload.get("count"), "count")
    uniques = _count(payload.get("uniques"), "uniques")
    if uniques > total:
        raise SnapshotError("uniques must not exceed count")
    clones = payload.get("clones")
    if not isinstance(clones, list) or len(clones) > MAX_DAILY_ENTRIES:
        raise SnapshotError(f"clones must be a list of at most {MAX_DAILY_ENTRIES} entries")

    daily = []
    seen_dates = set()
    for index, entry in enumerate(clones):
        if not isinstance(entry, dict) or set(entry) != {"timestamp", "count", "uniques"}:
            raise SnapshotError(f"clones[{index}] must have timestamp, count, and uniques")
        stamp = _timestamp(entry["timestamp"], f"clones[{index}].timestamp")
        day = stamp.date().isoformat()
        if day in seen_dates:
            raise SnapshotError(f"duplicate clone date: {day}")
        seen_dates.add(day)
        count = _count(entry["count"], f"clones[{index}].count")
        day_uniques = _count(entry["uniques"], f"clones[{index}].uniques")
        if day_uniques > count:
            raise SnapshotError(f"clones[{index}].uniques must not exceed its count")
        daily.append({"date": day, "count": count, "uniques": day_uniques})
    daily.sort(key=lambda item: item["date"])

    return {
        "schema_version": 1,
        "repository": repository,
        "captured_at": captured.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "github-traffic-clones",
        "window_days": len(daily),
        "count": total,
        "uniques": uniques,
        "daily": daily,
        # GitHub's headline total and the daily rows should agree; record
        # disagreement as evidence instead of rewriting either number.
        "daily_count_sum": sum(item["count"] for item in daily),
        "totals_match": sum(item["count"] for item in daily) == total,
    }


def write_snapshot(snapshot: dict, output: Path, force: bool = False) -> None:
    if output.exists() and not force:
        raise SnapshotError(f"refusing to overwrite existing snapshot: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(dir=output.parent, prefix=output.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(snapshot, handle, indent=2, sort_keys=True)
            handle.write("\n")
        os.replace(tmp_name, output)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path, help="traffic-clones JSON export")
    parser.add_argument("--repository", required=True, help="owner/name")
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--captured-at", help="ISO 8601 UTC timestamp; defaults to now")
    parser.add_argument("--force", action="store_true", help="allow replacing an existing snapshot")
    args = parser.parse_args(argv)
    captured_at = args.captured_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        snapshot = normalize(payload, args.repository, captured_at)
        write_snapshot(snapshot, args.output, force=args.force)
    except (OSError, json.JSONDecodeError, SnapshotError) as exc:
        print(f"clone_snapshot: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {args.output} ({snapshot['count']} clones, {snapshot['uniques']} uniques)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
