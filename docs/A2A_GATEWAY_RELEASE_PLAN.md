# A2A / MCP / Jarvis Production Release Plan

## Current verified boundary
The public Agent Network repository already contains `.well-known/agent-card.json` and `.well-known/agent.json`. The existing card describes the currently available public MCP as read-only and disables streaming/push notifications. Do not overwrite it with a card claiming a task endpoint, WebSocket tunnel, push notifications or A2A execution until those services are actually deployed and tested.

The existing Hugging Face Space is the public read-only MCP application. The proposed `api.securesupplies.us` host, FastAPI gateway, durable A2A task store and Mac companion tunnel have not been verified as deployed production services.

## A2A v1.0 requirements
Use the current A2A v1.0 Agent Card structure and publish at `/.well-known/agent-card.json`. The card must accurately declare supportedInterfaces, protocol binding/version, capabilities, security requirements and skills. Do not advertise an HTTP+JSON, JSON-RPC, gRPC or WebSocket interface unless it exists. The previous `/.well-known/agent.json` path is a legacy compatibility location, not the canonical v1.0 discovery path.

Reference: https://a2a-protocol.org/v1.0.0/specification/

## Implementation stages
1. **Environment inventory:** identify the actual cloud host, DNS zone, Netlify/Cloudflare ownership, runtime, deploy method, secret store and rollback path. No unverified DNS changes.
2. **Schema boundary:** separate Creator Network affiliate data from Jarvis task/worker state unless a documented shared-schema design is approved. The Creator Network project did not contain the Jarvis task/node/audit tables assumed by the prototype.
3. **Durable task model:** task ID, tenant, requester, assigned worker, skill, payload schema version, approval state, status, sequence number, idempotency key, lease, retries, timeout, result, failure code, timestamps and audit references.
4. **Authorization:** short-lived signed tokens or OAuth with issuer, audience, subject, tenant, scope, expiry and skill/task restrictions. No long-lived shared token or query-string bearer secret.
5. **Worker state machine:** submitted -> queued -> claimed -> working -> input_required / completed / failed / cancelled. Persist acknowledgements and sequence cursors; use leases to prevent double execution.
6. **Mac companion:** authenticated TLS channel; explicit handler allowlist; typed payload/result schemas; real handlers only; no placeholder success; cloud work continues when Mac is offline.
7. **MCP boundary:** read-only by default; fixed typed tools; no arbitrary SQL, shell, generic URL fetch or client-selected privileged actions.
8. **Observability:** redacted logs, heartbeat, task latency, retry/dead-letter queue, queue depth, dependency health, deployment SHA and audit trail.
9. **Staging acceptance:** schema validation, auth denial, tenant isolation, replay/idempotency, duplicate concurrency, offline deferral, reconnect replay, handler failure, payload limits, secret redaction, queue recovery and no-Mac cloud continuity.
10. **Production release:** only after staging tests pass, backup and rollback are proven, security review is signed off and owner approval is recorded.

## Supplied prototype defects
- Assumed `jarvis_audit_log`, `jarvis_tasks`, `jarvis_nodes` and `commercial_leads` tables not present in the inspected Creator Network schema.
- Task sender and companion expect inconsistent task-envelope fields.
- Companion contains hard-coded/synthetic success responses for local model inference and security audits.
- Token in WebSocket query string can leak via logs and telemetry.
- In-memory connection registry is not a durable task queue.
- Shared gateway token is not per-agent/per-tenant RBAC.
- MCP endpoint accepts a tool name from the caller and needs strict server-side tool/argument allowlists.
- No task lease, duplicate handling, retry/dead-letter semantics, cancellation, size limits or production observability.

## Release status
All items above are design and acceptance requirements. They are not evidence of a deployed A2A gateway, live Jarvis tunnel, or production migration.
