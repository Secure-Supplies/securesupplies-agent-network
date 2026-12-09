#!/usr/bin/env python3
"""Read-only stdio MCP adapter for the durable ingestion ledger.

Only inspection tools are registered. No ingestion, mutation, worker, or sink
operation is exposed by this server.
"""
from __future__ import annotations

import json
import os
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from tools.durable_ingestion_readonly import (
    ReadOnlyLedgerInspector,
    read_only_capability_status,
)

mcp = FastMCP("Secure Supplies Durable Ingestion - Read Only")


def _inspector() -> ReadOnlyLedgerInspector:
    read_only_capability_status()
    db_path = os.getenv("SSG_DURABLE_LEDGER_PATH", "").strip()
    if not db_path:
        raise RuntimeError("SSG_DURABLE_LEDGER_PATH must identify an existing ledger; no database will be created")
    return ReadOnlyLedgerInspector(Path(db_path))


@mcp.tool()
def ssg_durable_ledger_capabilities() -> str:
    """Report read-only capability flags; never starts workers or live execution."""
    return json.dumps(read_only_capability_status(), sort_keys=True)


@mcp.tool()
def ssg_durable_ledger_checkpoint_state() -> str:
    """Read the derived checkpoint summary and event-state counts."""
    return json.dumps(_inspector().checkpoint_state(), sort_keys=True)


@mcp.tool()
def ssg_durable_ledger_lease_state() -> str:
    """Read current ingestion lease metadata with the fencing token redacted."""
    return json.dumps(_inspector().lease_state(), sort_keys=True)


@mcp.tool()
def ssg_durable_ledger_dead_letter_counts() -> str:
    """Read event status and quarantine counts; no rows are modified."""
    counts = _inspector().counts()
    return json.dumps({
        "dlq_exhausted": counts.get("dlq_exhausted", 0),
        "quarantined": counts.get("quarantined", 0),
        "all_status_counts": counts,
    }, sort_keys=True)


@mcp.tool()
def ssg_durable_ledger_idempotency_status(event_key: str) -> str:
    """Read one event's idempotency status without changing replay history."""
    return json.dumps(_inspector().idempotency_status(event_key), sort_keys=True)


if __name__ == "__main__":
    mcp.run(transport="stdio")
