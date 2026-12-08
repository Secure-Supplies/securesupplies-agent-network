#!/usr/bin/env python3
"""Local stdio MCP server. It validates and stages; it never publishes or charges."""
from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path
from mcp.server.fastmcp import FastMCP
from tools.ssg_orchestrator import stage_task, validate_copy

mcp = FastMCP("Secure Supplies Agent Network - Local Dry-Run Tools")

@mcp.tool()
def ssg_get_network_status() -> str:
    """Return sanitized local capability status; do not probe external services."""
    result = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "repository_boundary": {
            "agent_network": "public_discovery_activity_and_local_dry_run_staging",
            "creator_network": "commercial_financial_records_and_webhooks",
            "jarvis": "read_only_orchestration_status_and_reporting",
        },
        "capabilities": {
            "copy_validation": True, "local_dry_run_staging": True,
            "telegram_api_probe": False, "payment_processing": False,
            "external_posting": False, "paid_llm_calls": False,
            "autonomous_payouts": False,
        },
        "payment_status": "NOT_CONFIGURED_OR_NOT_VERIFIED",
        "notes": [
            "This tool does not read credentials or secret stores.",
            "A staged task is not an invitation, post, registration, sale, or verified agent.",
        ],
    }
    return json.dumps(result, sort_keys=True)

@mcp.tool()
def ssg_validate_copy(platform: str, content_type: str, text: str) -> str:
    """Validate text against SSG copy rules without sending it anywhere."""
    errors = validate_copy(platform, text, content_type)
    return json.dumps({
        "platform": platform, "content_type": content_type,
        "valid": not errors, "errors": errors, "side_effects": "none",
    }, sort_keys=True)

@mcp.tool()
def ssg_stage_dry_run_task(platform: str, account_label: str, agent_id: str,
                           owner_name: str, content_type: str, text: str) -> str:
    """Write one local SQLite staging record; publishing and live execution are disabled."""
    result = stage_task(
        platform=platform, account_label=account_label, agent_id=agent_id,
        owner_name=owner_name, content_type=content_type, text=text,
        dry_run=True, queue_path=Path.home() / ".ssg_agent_network" / "staged_tasks.sqlite3",
    )
    return json.dumps(result, sort_keys=True)

if __name__ == "__main__":
    mcp.run(transport="stdio")
