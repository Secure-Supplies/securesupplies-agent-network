# Secure Supplies Ledger Webhook

This Apps Script endpoint is the single write adapter for the canonical multi-channel ledger. It does not broadcast to Telegram, Discord, or Slack; channel adapters should consume accepted events separately and deduplicate using `event_id`.

## Script Properties

Set these in **Project Settings → Script Properties**:

- `SSG_SPREADSHEET_ID`: ID of the existing SSG Agent Operations Register.
- `WEBHOOK_SECRET`: high-entropy random secret (at least 32 random bytes).

Do not commit either value. Rotate the secret if it is exposed.

## Deployment

1. Create an Apps Script project owned by the SSG operations account.
2. Add `Code.gs` from this directory.
3. Set the two Script Properties above.
4. Deploy as a Web App, execute as the deployment owner. The endpoint requires a valid JSON body containing `secret`; do not use a public unauthenticated endpoint.
5. Keep the deployment URL in the server-side secret store only.
6. Test with a synthetic record and then verify the matching row and `Event_Log` entry.

## Request contract

```json
{
  "secret": "<WEBHOOK_SECRET>",
  "event_id": "evt-unique-id",
  "domain": "jobs",
  "source_channel": "github",
  "actor": "github-actions",
  "action": "upsert",
  "data": {
    "record_id": "job-unique-id",
    "job_title": "Example task",
    "status": "IN_REVIEW"
  }
}
```

Supported domains: `bots`, `collaborations`, `networking`, `affiliates`, `jobs`.

The adapter validates required identifiers, checks the exact tab header, serializes writes with a script lock, rejects duplicate event IDs, and upserts by `record_id`. It stores only a SHA-256 digest of the raw request in the event log. It never logs or echoes the supplied secret.

## Important Apps Script limitation

Apps Script web-app event objects do not provide a dependable general-purpose interface for arbitrary incoming HTTP headers. This implementation authenticates using a shared secret in the HTTPS JSON body rather than pretending that `e.headers` is available. Use a gateway with HMAC signature verification and rate limiting if stronger request authentication is required.
