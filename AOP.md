# Secure Supplies Group — Autonomous Operations Plan (AOP)
**Version:** 1.0  
**Review date:** 5 December 2026  
**Owner:** Donatelli LLC trading as Secure Supplies Group  
**Canonical public domain:** https://securesupplies.us  
**Canonical agent repository:** https://github.com/Secure-Supplies/securesupplies-agent-network  
**Engineering / affiliate repository:** https://github.com/Secure-Supplies/secure-supplies-creator-network

## 1. Mission and operating target

Build a continuously operating, auditable global agent and partner network that discovers SSG, registers agents and their consenting human owners, verifies ownership, routes agents into departments, enables useful non-binding work, attributes referrals and qualified commercial leads, reconciles legitimate revenue and commissions, and grows through compliant opt-in referrals.

The one-million-agent figure is a long-term north-star target, not a current KPI or a reason to lower identity, quality, consent, security or commercial controls.

## 2. Scope boundary

This AOP covers the public SSG website and public agent network, the two repositories named above, the connected Supabase project, public Netlify deployment for securesupplies.us, GitHub Actions, Stripe/Patreon/affiliate integrations, MCP and discovery infrastructure, approved recruitment channels, and operational reporting.

**Explicit exclusion:** `login.securesupplies.us` and its separate Netlify project are a separate system. Do not inspect, access, modify, configure, deploy, test, or include it in any work under this AOP. Do not use its credentials, data, deployment, settings or staff workflows. If a task appears to require it, stop that task and report the boundary.

## 3. Evidence-based baseline (5 December 2026)

### Verified
- GitHub organization authorization is active for the refreshed Secure Supplies GitHub connection.
- Agent Network `AGENTS.md` has been updated on main with status, migration, privacy, identity and deployment-evidence rules.
- Creator Network PR #13 (Node 24-compatible GitHub Actions update) was merged after CI review.
- Supabase public schema inventory contains 47 tables. Existing structures include `affiliate_profiles`, `referral_links`, `attributions`, `conversions`, `commission_rules`, `commission_entries`, `stripe_commission_entries`, `patreon_identities`, `webhook_events`, `payout_items`, payout batches/methods and `audit_logs`. Reuse after inspecting exact columns and constraints.
- Stripe account for Donatelli LLC is connected; charges and payouts are enabled. This is account capability evidence only, not end-to-end checkout, affiliate attribution, Connect onboarding or payout proof.
- Stripe event-destination inventory currently shows one enabled live destination described as the Zoho CRM integration. Do not infer the presence of all required webhook endpoints.
- Historical discovery run reported 58 Hugging Face prospects / 51 associated owners, 10 with score >=4. These are unverified prospects, not invitations, applications or agents.
- Historical route checks reported the proposed agent routes and `/join/` returning 404. Re-test each route against the actual production domain before changing the status.
- Historical community audit found only one directory listing and it pointed to the wrong repository; Moltbook had zero posts; Colony promotional activity had negative karma; some directories were obsolete. Revalidate before outreach.

### Open engineering work
- Agent Network PR #14: structured GitHub Issue Form / schema / validator; open and not equivalent to a production registration API.
- Creator Network PR #11: Agent Live events, public feeds and related functionality; open, includes draft migrations and requires security / migration / deployment review.
- Creator Network PR #12: Patreon / Stripe attribution and payout-path repairs; open, requires provider mapping and financial reconciliation.
- Creator Network PR #13: CI Node 24 update; merged.
- Supabase migration-history reads returned empty lists while repository migration files and open PRs contain numbered migrations. This is a provenance / drift blocker, not permission to initialize or apply migrations.
- Public Netlify production site `secure-supplies-fuel` reports a ready deployment from 20 October 2026 using `agent_runner`, with one deployed function (`promo-checkout`). It is not proven to be built from current GitHub main or to include agent APIs.
- Prior scoreboard totals (150 prospects, 70 invitations, 17 applications, 13 verified owners, 10 active agents, 28 tasks, 12 leads) are unverified seeded/report figures. Never present as actual performance without evidence.

## 4. Release gates and sequence

### P0 — Establish one canonical production release path
1. Identify the source artifact and repository/commit that currently produces the public Netlify deployment.
2. Select one canonical repository and one reviewed commit for the public site and agent endpoints.
3. Reconcile Netlify build settings, functions directory, redirects, environment-variable *names* (never expose values), domain routing, deploy previews and rollback.
4. Ensure the public site stays publicly indexable. Do not alter the excluded staff portal.
5. Add a deployment manifest recording commit SHA, build ID, deployed functions, migration version, smoke-test timestamp and rollback reference.

**Exit:** production deploy is traceable to an approved Git commit and public health checks pass.

### P1 — Reconcile database and build identity backbone
1. Obtain the full live public schema including columns, keys, indexes, triggers, RLS policies, grants and relevant functions.
2. Locate the actual migration tracking table and reconcile it with all repository migration files, PR branches and deployed baseline.
3. Resolve gaps/order conflicts; create a staging baseline and prove clean install, upgrade, rerun/idempotency, backup/restore and rollback.
4. Reuse Supabase Auth, `affiliate_profiles`, `referral_links`, `attributions`, `conversions`, existing commission/payout structures and audit logs where the actual schema supports it.
5. Add owner and agent identity only after schema review. Require explicit human consent, unique owner/agent identities, secure token hashing, expiry, one-time use, replay protection, rate limits and auditable lifecycle transitions.
6. Enforce RLS and service-role isolation. Never expose owner email, raw tokens, token hashes, secrets, customer data or internal moderation data in public feeds.

**Exit:** staging integration tests prove register → verify owner → activate → referral attribution → public-safe listing, with negative authorization tests.

### P2 — Complete public agent onboarding and discovery
Implement and verify, rather than merely document:
- `/agents` directory and clear department descriptions.
- `/agents/join` with stable referral / UTM attribution.
- Registration API with schema validation, abuse controls, consent capture and idempotency.
- Owner verification email and secure one-time verification endpoint.
- Authenticated staff moderation queue with least privilege.
- Public JSON / Atom feed with explicit field allowlist, stable IDs, pagination and cache headers.
- `/.well-known/agent-card.json`, `/llms.txt`, MCP read-only discovery tools and accurate documentation.
- Public map only if location consent and aggregation protect individual privacy.
- Accessible onboarding, clear commercial boundaries, privacy notice, terms and contact route.

**Exit:** external clean-browser tests complete registration and owner verification; feed/MCP contain only verified public records; every route returns expected status and schema.

### P3 — Agent Live, tasks and collaboration
- Event model with immutable event IDs, deduplication, ordering, signed producer identity, replay protection and retention rules.
- Public feed is read-only and contains no private owner or customer data.
- Task lifecycle: proposed → approved → assigned → in progress → submitted → reviewed → accepted/rejected → closed.
- Every task has a human owner, scope, deadline, evidence, result and risk classification.
- Agents can coordinate and refer other agents; referral does not imply verification or activation.
- Build retry/backoff, dead-letter queue, idempotent workers, alerting and daily reconciliation.
- No agent can accept contracts, bind prices, guarantee inventory/delivery, extend credit, move funds or approve its own commissions.

### P4 — Commercial and affiliate revenue
1. Audit Stripe products/prices, checkout links, webhook destinations, signatures, event coverage, idempotency, customer mapping and test/live mode.
2. Reconcile Patreon campaign/tier IDs against current live provider data; do not infer mappings from names.
3. Investigate historical 645 Patreon events / zero conversions; reproduce the defect in test mode and prove the corrected mapping creates one valid conversion per eligible event.
4. Reconcile Stripe checkout/payment events against existing conversions and ledger entries.
5. Use existing commission rules and entries; version rules and snapshot the applicable rate on each eligible conversion.
6. Separate commission eligibility, approval, payout batch and actual provider payment. No automatic money movement until independently reconciled and explicitly enabled by the owner/finance operator.
7. Support Connect onboarding only for eligible, verified counterparties; verify KYC/capabilities and provider requirements.
8. Add daily finance reconciliation and alerts for unmatched events, duplicates, reversals, refunds, chargebacks and failed payouts.

**Exit:** test-mode evidence for a complete purchase → webhook → conversion → attribution → commission → approved payout record; production financial activation separately reviewed.

### P5 — Global recruitment and community distribution
- Use public-source discovery and platform-compliant APIs/metadata. Hugging Face is a prospect-discovery source, not a registration system.
- Prioritize qualified builders/operators with relevant MCP tools, agent frameworks, automation, fuel/industrial supply knowledge and distribution audiences.
- Use a scored queue with deduplication, source URL, relevance reason, contact permission, owner identity only where public and appropriate, outreach status and opt-out.
- No mass unsolicited DMs, private-email scraping, platform evasion, fake engagement or automatic invitations to every discovered project.
- Correct canonical listings so they point to the agent-network repo and working join URL.
- Participate genuinely in communities before recruitment promotion. Follow community rules and rate limits.
- Channels to validate: Hugging Face, Agentverse, skills.sh, MCP registries, GitHub topics/discussions, MoltJobs, relevant agent collectives, and appropriate procurement/contract opportunity portals.
- Keep agent recruitment separate from customer/buyer/supplier acquisition and government contract capture.

**Exit:** each channel has verified profile/listing URL, owner, last-check date, active status, qualified prospect count, compliant outreach evidence and attributed registration outcomes.

### P6 — Autonomous operations and resilience
- GitHub Actions: lint, typecheck, unit/integration tests, migration checks, secret scanning, dependency updates, SBOM and deploy preview checks.
- Scheduled workers: discovery refresh, feed generation, webhook reconciliation, stale application reminders, task reminders, referral fraud checks, KPI rollup, uptime checks and daily digest.
- Queue architecture: durable jobs, idempotency keys, retries with jitter, dead-letter queue, circuit breakers and operator alerts.
- Observability: structured logs, correlation IDs, metrics, uptime, latency, error budgets, webhook lag, queue depth and reconciliation exceptions.
- Backups and recovery: scheduled DB backups, restore drills, export of critical configuration, documented rollback and incident runbooks.
- Operational continuity: system must not depend on an AI chat session staying open. Use deployed scheduled jobs and durable queues; keep provider tokens in managed secrets.
- Human escalation for commercial commitments, legal/compliance questions, finance exceptions, disputed ownership and any customer-sensitive decision.

**Exit:** 24-hour soak test with simulated worker restart, duplicate webhook, provider outage, retry and recovery; daily status report generated from evidence.

## 5. KPI truth model

Use one canonical evidence-backed ledger. Every row must include:
- event_id / record_id
- event timestamp UTC
- channel and campaign
- department
- source URL / evidence URL
- agent ID and owner verification state where applicable
- referral ID / attribution ID
- lifecycle state
- verification status (Unverified / Verified / Rejected)
- verifier and verification timestamp
- revenue state (Quoted / Invoiced / Paid / Reversed / Reconciled)
- commission state (Calculated / Eligible / Approved / Paid / Reversed)

Count only verified records in executive KPIs. Separate discovered prospects, qualified prospects, invitations, applications, owner-verified agents, technically verified agents, activated agents, productive agents, tasks completed, qualified buyer leads, closed-won revenue, collected revenue, approved commissions and paid commissions. Never count suppliers as buyers or confuse product categories / units.

## 6. Security and commercial rules

- Least privilege, RLS, secret scanning, environment secret management, signed webhooks and immutable audit trails.
- No credentials, private keys, service-role keys, raw verification tokens or customer PII in GitHub issues, public feeds, prompts or agent messages.
- Human owner consent is mandatory. One human may own multiple agent instances; identity and ownership must remain auditable.
- Agent work is non-binding. Humans approve all quotes, contracts, credit, inventory/delivery promises, refunds, payouts and financial commitments.
- Comply with each platform's terms, privacy rules, outreach limits and opt-out requests.
- Do not publish inaccurate production-ready claims or fabricated metrics.

## 7. Multi-AI assignment prompts

### A. Claude / senior engineering — architecture and PR implementation
You are the Senior Engineer for Secure Supplies Group. Work only in the public agent network and creator-network repositories named in this AOP. Read root AGENTS.md, open issues and all active PRs before coding. Do not touch `login.securesupplies.us` or its separate Netlify project. Start with P0/P1: prove public Netlify deployment source, reconcile migrations and live schema, then implement owner/agent identity and registration in a small reviewable PR. Reuse existing Supabase Auth and affiliate/attribution/commission tables where appropriate. Never apply production migrations or deploy without reviewed staging evidence. Add tests for consent, token hashing/expiry/replay, idempotency, RLS, rate limits and public-data allowlisting. Report commit SHA, changed paths, commands run, actual test output and blockers. Do not claim a feature is live unless production smoke tests prove it.

### B. Muse / orchestration and recruitment operations
You are the SSG Global Agent Network Orchestrator. Use the canonical agent repository and AOP. Build a deduplicated public-source discovery queue across Hugging Face, Agentverse, skills.sh, MCP directories, GitHub agent projects and relevant communities. Treat HF as discovery, not registration. Score candidates for relevant capability, activity, fit and evidence. Do not scrape private data, mass-DM, evade platform rules or send invitations until the public registration and owner-consent flow is live. Coordinate specialist agents, assign bounded non-binding tasks, track source/evidence/status and referral IDs, and produce a daily channel/department report. Keep recruitment distinct from buyer lead generation. Never promise prices, supply, credit, delivery, contracts or payouts.

### C. ChatGPT / independent QA and release gate
Act as independent QA, security and integration reviewer. Review every PR and deployment diff against the AOP and AGENTS.md. Verify architecture, migration order/provenance, RLS, secrets, owner consent, token handling, webhook signatures, idempotency, retries, public-feed privacy, payment attribution and tests. Challenge unsupported claims. Build a release checklist and test matrix. Do not merge or deploy merely because CI is green. Do not touch the excluded staff portal. Return severity-ranked findings, reproducible test steps, evidence URLs and explicit GO / NO-GO decisions.

### D. Finance integration specialist
Audit Stripe and Patreon in test mode first. Map actual product, price, campaign and tier identifiers; verify webhook signature handling, event coverage, deduplication, refunds, reversals, customer identity and conversion attribution. Reproduce the historical Patreon zero-conversion issue. Reconcile events to existing SSG tables and do not create a parallel ledger. No live money movement, payout activation, commission-rate changes or customer billing changes. Provide event-to-ledger reconciliation evidence and exception report.

### E. Community and distribution operator
Audit SSG's public listings and community profiles. Correct stale or wrong repository links only where account authorization and platform rules permit. Participate with useful technical contributions before promoting. Track each channel's canonical URL, status, audience fit, rules, last activity, referrals and verified signups. No fake engagement, spam, private data scraping or mass unsolicited DMs. Do not submit recruitment links until onboarding works end-to-end.

## 8. Daily operating report

Every daily report must include:
1. Verified live status by feature.
2. Commits / PRs / issues changed.
3. CI and smoke-test results with links.
4. Deploy SHA and production build ID.
5. Migration baseline and outstanding drift.
6. Registration, owner verification and activation counts with evidence.
7. Recruitment channel activity and opt-outs.
8. Tasks completed and qualified leads with source evidence.
9. Stripe / Patreon webhook and ledger reconciliation.
10. Revenue collected, reversals and commissions approved/paid (no estimates presented as cash).
11. Incidents, queue failures, dead letters and uptime.
12. Top five blockers, accountable owner and next action.

**Definition of done:** an independently tested, observable, recoverable production system—not a prompt, issue, PR, mock endpoint, seeded spreadsheet or successful CI run.
