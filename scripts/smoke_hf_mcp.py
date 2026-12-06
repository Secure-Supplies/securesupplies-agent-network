#!/usr/bin/env python3
"""Smoke-test the Secure Supplies Gradio MCP endpoint using Streamable HTTP."""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
import uuid

BASE = os.environ.get(
    "SSG_HF_SPACE_URL",
    "https://securesupplies-secure-supplies-agent-network.hf.space",
).rstrip("/")
MCP_URL = os.environ.get("SSG_HF_MCP_URL", BASE + "/gradio_api/mcp/")
TOKEN = os.environ.get("HF_TOKEN", "")
TIMEOUT = min(max(int(os.environ.get("MCP_TIMEOUT_SECONDS", "20")), 3), 60)


def request(url: str, payload: dict | None = None, session_id: str | None = None):
    headers = {
        "Accept": "application/json, text/event-stream",
        "User-Agent": "ssg-hf-mcp-smoke/1.0",
    }
    if payload is not None:
        headers["Content-Type"] = "application/json"
    if TOKEN:
        headers["Authorization"] = "Bearer " + TOKEN
    if session_id:
        headers["Mcp-Session-Id"] = session_id
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data else "GET")
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as response:
            raw = response.read().decode("utf-8", "replace")
            sid = response.headers.get("Mcp-Session-Id")
            content_type = response.headers.get("Content-Type", "")
            if "text/event-stream" in content_type:
                events = []
                for block in raw.split("\n\n"):
                    lines = [line[5:].strip() for line in block.splitlines() if line.startswith("data:")]
                    if lines:
                        for line in lines:
                            try:
                                events.append(json.loads(line))
                            except json.JSONDecodeError:
                                pass
                return response.status, sid, events or raw
            try:
                return response.status, sid, json.loads(raw) if raw else {}
            except json.JSONDecodeError:
                return response.status, sid, {"non_json": raw[:500]}
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", "replace")[:500]
        raise RuntimeError(f"HTTP {exc.code} from {url}: {detail}") from exc
    except Exception as exc:
        raise RuntimeError(f"Request failed for {url}: {type(exc).__name__}: {exc}") from exc


def rpc(method: str, params: dict | None = None, session_id: str | None = None):
    payload = {
        "jsonrpc": "2.0",
        "id": str(uuid.uuid4()),
        "method": method,
        "params": params or {},
    }
    status, sid, result = request(MCP_URL, payload, session_id)
    if status not in (200, 202):
        raise RuntimeError(f"Unexpected HTTP status {status}")
    candidates = result if isinstance(result, list) else [result]
    for candidate in candidates:
        if isinstance(candidate, dict) and candidate.get("id") == payload["id"]:
            if "error" in candidate:
                raise RuntimeError(f"MCP {method} error: {candidate['error']}")
            return candidate.get("result"), sid
    # Some Streamable HTTP servers return the JSON-RPC response directly.
    if isinstance(result, dict) and ("result" in result or "error" in result):
        if "error" in result:
            raise RuntimeError(f"MCP {method} error: {result['error']}")
        return result.get("result"), sid
    raise RuntimeError(f"No JSON-RPC response for {method}: {str(result)[:500]}")


def main() -> int:
    print(f"Space: {BASE}")
    print(f"MCP:   {MCP_URL}")
    status, _, health = request(BASE)
    if status != 200:
        raise RuntimeError(f"Space root health check returned HTTP {status}")
    print("PASS: Space HTTP root is reachable")

    initialized, session = rpc(
        "initialize",
        {
            "protocolVersion": "2025-03-26",
            "capabilities": {},
            "clientInfo": {"name": "ssg-mcp-smoke", "version": "1.0.0"},
        },
    )
    print("PASS: MCP initialize", initialized)
    request(MCP_URL, {"jsonrpc": "2.0", "method": "notifications/initialized"}, session)

    listed, session = rpc("tools/list", {}, session)
    tools = listed.get("tools", []) if isinstance(listed, dict) else []
    names = {item.get("name") for item in tools}
    required = {"get_network_overview", "get_registration_instructions", "list_open_missions"}
    missing = sorted(required - names)
    if missing:
        raise RuntimeError("MCP tools missing: " + ", ".join(missing))
    print("PASS: tools/list ->", ", ".join(sorted(names)))

    called, session = rpc("tools/call", {"name": "get_network_overview", "arguments": {}}, session)
    if not isinstance(called, dict) or called.get("isError"):
        raise RuntimeError("get_network_overview tool call failed: " + str(called)[:500])
    print("PASS: tools/call get_network_overview")
    print("MCP endpoint is reachable and the read-only tool call succeeded.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print("FAIL:", exc, file=sys.stderr)
        raise SystemExit(1)
