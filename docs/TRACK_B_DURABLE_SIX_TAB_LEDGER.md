# Track B Durable Six-Tab Observation Ledger

This implementation is a local SQLite ledger and row-projection layer. It does **not** connect to Google Sheets, deploy Apps Script, receive public webhooks, or write to any live Workspace resource.

## Exact destination schema

Rows are serialized in the exact header order inspected read-only from `SSG Agent Operations Register`:

- `Bots_Agents` — 13 columns
- `Collaborations` — 14 columns
- `Network_Directory` — 13 columns
- `Affiliates` — 14 columns
- `Jobs` — 13 columns
- `Event_Log` — 9 columns

`Sheet1`, `GitHub_Traffic_Archive`, and `KPI_Dashboard` are existing auxiliary tabs; this writer does not route operational observations into them.

## Local run

```bash
PYTHONDONTWRITEBYTECODE=1 python scripts/track_b_durable_ledger.py \
  --db-path ./var/track-b-ledger.sqlite3 \
  --payload-file ./fixtures/track-b-observations.json
```

The SQLite file is created locally if absent. Use test or staged input only. Each observation and its Event_Log/entity-tab projections are committed in one `BEGIN IMMEDIATE` transaction. A unique idempotency key is derived from `(channel, external_event_id, entity_type)`; actor changes do not create a new event. Repeated deliveries are recorded in a duplicate-delivery audit table, with payload changes marked as conflicts. The first persisted observation remains canonical.

## Verification boundary

Every inbound webhook is an `UNVERIFIED_OBSERVATION`, even when it contains `verified_conversion: true`. Ambiguous boolean values are rejected. A conversion can only be promoted by the local `authorize_conversion` method when both `SSG_CONVERSION_AUTH_TOKEN` and `SSG_CONVERSION_VERIFIERS` are configured and the supplied token and verifier name match. The verifier name is an audited claim gated by the shared secret and allowlist; it is not cryptographic proof of an individual's identity. No HTTP route exposes this method.

Authorization updates only `Event_Log.result` to `VERIFIED_CONVERSION`; the entity tabs retain their existing exact schemas and are not expanded with invented columns. Global verified conversions remain `NOT_ESTABLISHED`; Jarvis `global_verified_cycles` remains `0 / NOT_ESTABLISHED`.

## Production boundary

No Google Sheets writes, Apps Script deployments, webhook cutovers, credentials, live endpoints, public campaigns, or financial actions are performed. A later Sheets exporter must validate the live tab names and headers again, use a separate explicit approval gate, and implement idempotent recovery for partial multi-tab writes before any production connection is enabled.
