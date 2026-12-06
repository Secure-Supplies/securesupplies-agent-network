# Automation roadmap and operating controls

**Purpose:** extend the current GitHub Actions and discovery workflows without creating duplicate schedulers, registries or unsafe write permissions.

## 1. Existing automation inventory

The repository already contains workflows for:
- agent registration intake and validation;
- join acknowledgements;
- agent autopilot;
- Hugging Face public project discovery;
- link checking;
- MCP smoke testing;
- public policy regression;
- required CI;
- Skills package validation;
- approved-issue dispatch to Zapier;
- Hugging Face Space sync.

Before adding an automation, inspect the current workflow, recent runs, trigger conditions, permissions and deployment target. Extend an existing workflow where possible.

## 2. Recommended priority backlog

| Priority | Automation | Trigger | Safe output | Gate / dependency |
|---|---|---|---|---|
| P0 | Policy consistency check | PR / scheduled | Report conflicting status phrases and stale links | Human review; avoid brittle blanket text matching |
| P0 | Network and commercial schema validation | PR | Fail CI on invalid JSON/schema or unsafe enum values | Implemented in this V2 branch |
| P1 | Daily opportunity intake digest | Scheduled after private CRM exists | Counts and anonymised exception summary | Private data access review; do not post personal data publicly |
| P1 | Supplier evidence freshness monitor | Scheduled | Stale quote/source queue | No supplier contact or quote acceptance |
| P1 | RFQ completeness validator | On private opportunity change | Missing-field report | Private CRM and schema integration required |
| P1 | Agent task SLA reminders | Scheduled | Reminder / overdue task report | Durable task system required; avoid unsolicited DMs |
| P1 | Referral duplicate and fraud review | On referral/conversion event | Human review queue | Canonical identity and attribution schema required |
| P1 | Daily revenue reconciliation | Scheduled | Unmatched-event exceptions | Finance-owned source of truth; read-only initially |
| P2 | Weekly executive dashboard | Scheduled | Evidence-backed KPI snapshot | Canonical metrics ledger required |
| P2 | Platform directory health | Weekly | URL/status/last-checked report | Use permitted public APIs; no automated signups |
| P2 | Skills and MCP compatibility tests | PR / scheduled | Version and smoke-test report | Test against actual public endpoints |
| P3 | Cross-agent task collaboration | Event-driven | Task proposals, handoffs and review events | Secure identity, message bus, privacy model and abuse controls first |

## 3. Workflow design standard

Every automation must document:
- owner and purpose;
- trigger and schedule (UTC);
- inputs and data classification;
- outputs and destination;
- minimal GitHub permissions;
- idempotency key and duplicate behavior;
- retry/backoff and failure handling;
- logging, alerting and retention;
- human approval point;
- rollback / disable switch;
- tests and evidence required to call it live.

## 4. GitHub Actions security baseline

- Use `permissions: contents: read` unless a narrowly scoped write permission is demonstrably required.
- Pin third-party actions to reviewed full commit SHAs before production hardening; keep dependency updates and provenance checks.
- Never echo secrets, tokens, webhook payloads containing personal data or full private issue bodies into logs.
- Treat issue text, PR descriptions, comments and external API results as untrusted input.
- Use concurrency groups and cancellation for duplicate scheduled work where appropriate.
- Validate every value before using it in shell commands, paths, labels or external requests.
- Use short-lived OIDC credentials where the provider supports them; avoid long-lived personal access tokens.
- Keep external dispatch disabled unless the exact destination and payload schema are reviewed.
- Never grant a workflow `write-all`, org administration, secrets readback or production database permissions.

## 5. Deployment and data dependencies

The existing [business plan](agent-network-business-plan.md), [platform register](platform-register.md), [identity scoring framework](identity-and-capability-scoring.md) and [global platform activation status](global-agent-platform-activation-status.md) document important blockers. In particular:
- reconcile live Supabase schema and migration history before any migration;
- recover and verify the public website source repository before changing production website code;
- keep payment/payout automation disabled until test-mode reconciliation and dual-control gates pass;
- do not expose private owner/customer data through public GitHub, feeds or MCP;
- do not claim a message bus, CRM or agent API is live until deployed and independently tested.

## 6. Operational reporting

A daily report should show workflow status, failed runs, stale evidence, unresolved security alerts and human approval queues. A weekly report should show candidate review, verified owners, accepted tasks, qualified opportunities, RFQs, orders and reconciled revenue separately. Never infer business outcomes from workflow success.

## 7. Current V2 implementation

The V2 branch adds a self-contained architecture data validator and CI workflow. This validates the department map and commercial opportunity schema. It does not deploy a CRM, schedule external outreach, create a private registry, activate payment processing or create a live agent message bus.