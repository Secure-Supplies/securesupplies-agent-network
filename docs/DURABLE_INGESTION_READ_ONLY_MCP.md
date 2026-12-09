# Durable Ingestion Read-Only MCP Adapter

This adapter is a separate local stdio MCP server. It is not a public endpoint and does not replace the existing agent-network MCP server.

## Start locally

1. Install the repository's existing MCP dependencies from `requirements-mcp.txt`.
2. Set `SSG_DURABLE_LEDGER_PATH` to an existing SQLite durable-ledger file.
3. Keep `SSG_WORKERS_ENABLED=false`, `SSG_LIVE_EXECUTION_ENABLED=false`, and `SSG_MAX_SPEND_USD=0.00`.
4. Run `python tools/durable_ingestion_mcp_server.py` through a local MCP host using stdio.

The server fails closed if the database path is absent, the ledger does not already exist, workers/live execution are enabled, or the spend ceiling is non-zero. It never initializes or migrates a database. SQLite is opened with `mode=ro` and `query_only=ON`.

## Exposed read-only tools

- `ssg_durable_ledger_capabilities` — guarded capability and accounting flags.
- `ssg_durable_ledger_checkpoint_state` — derived schema, status-count, and latest-attempt summary. The current schema has no dedicated checkpoint table.
- `ssg_durable_ledger_lease_state` — current lease owner/epoch/expiry metadata; the fencing token is redacted.
- `ssg_durable_ledger_dead_letter_counts` — dead-letter, quarantine, and event-status counts.
- `ssg_durable_ledger_idempotency_status` — status and replay count for one supplied event key.

No ingestion, lease-acquisition, retry, mutation, worker, external-sink, posting, or payment tools are registered by this adapter. It does not expose or modify production MCP endpoints. `global_verified_cycles` remains `0 / NOT_ESTABLISHED`; `global_verified_conversions` remains `NOT_ESTABLISHED`.
