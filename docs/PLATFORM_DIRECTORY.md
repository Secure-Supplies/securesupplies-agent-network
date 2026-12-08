# Secure Supplies Group — Platform Directory & Operations Board

**Review date:** 7 December 2026 (UTC)  
**Owner:** Secure Supplies Group / Donatelli LLC

This directory is a navigation and status register. A repository, branch, CI run, public link or connected bot does not prove that every feature is deployed or commercially operational. Status is scoped to the specific capability stated.

## Status legend

| Label | Meaning |
|---|---|
| **LIVE — VERIFIED (LIMITED)** | A public endpoint or specific integration was reached and the stated capability was tested. |
| **CONNECTED — TESTED** | An authorised connector can access the named surface and a controlled test action succeeded. |
| **CODE / LOCAL** | Source code or local run instructions exist; no production deployment is certified. |
| **PROTOTYPE / DEMO** | Simulated, synthetic or demonstration behaviour only. |
| **DESIGN STAGE** | Requirements and design exist; production application not verified. |
| **PRIVATE / OWNER ACCESS** | Private repository or account; requires authorised access. |
| **ARCHIVE / REFERENCE** | Historical or research material, not an active production service. |
| **NOT VERIFIED / HOLD** | A link or project is known, but the live capability or commercial status is not verified. |

## 1. Executive operations board

| System | Repository / entry point | Dashboard / settings | Verified status and limitation |
|---|---|---|---|
| **Agent Network** | [Public repository](https://github.com/Secure-Supplies/securesupplies-agent-network) | [Live public app](https://securesupplies-secure-supplies-agent-network.hf.space/) · [Read-only MCP](https://securesupplies-secure-supplies-agent-network.hf.space/gradio_api/mcp/) | Public app/MCP endpoint is available. MCP is read-only; no write-capable agent API or private owner dashboard is verified. |
| **Jarvis OS** | [Private repository](https://github.com/SecureSupplies/SECURE-SUPPLIES-JARVIS) | Local dashboard route: `http://127.0.0.1:8000/dashboard`; health route `/health`. | CODE / LOCAL. No public cloud dashboard or separate settings page verified. Local `.env` is not a hosted settings UI. |
| **SSG Trading** | [Private repository](https://github.com/SecureSupplies/ss-trading), branch `v2-development` | [Dashboard source](https://github.com/SecureSupplies/ss-trading/blob/v2-development/web/index.html) | PROTOTYPE / DEMO. Synthetic data and paper/simulation only. No live exchange connection or real order execution verified. |
| **SSG Fleet / Trucking** | [Private repository](https://github.com/Secure-Supplies/ssg-fleet-platform) | [Design book](https://github.com/Secure-Supplies/ssg-fleet-platform/tree/main/design-book) | DESIGN STAGE. No deployed operations dashboard or settings page verified. |
| **Creator / Affiliate Network** | [Public repository](https://github.com/Secure-Supplies/secure-supplies-creator-network) | [README](https://github.com/Secure-Supplies/secure-supplies-creator-network/blob/main/README.md) · [Admin guide](https://github.com/Secure-Supplies/secure-supplies-creator-network/blob/main/docs/ADMIN_GUIDE.md) | PROTOTYPE / PRODUCTION HOLD. Supabase has existing creator/affiliate tables; the proposed new attribution migration is not applied. No automated commission payout status is certified. |
| **Master Index** | [Private repository](https://github.com/Secure-Supplies/ssg-master-index) | Internal documentation | PRIVATE / OWNER ACCESS. |
| **Staff Portal** | [Private repository](https://github.com/SecureSupplies/securesupplies-portal) | [Existing login portal](https://login.securesupplies.us) | Existing portal URL is known; current repository-to-deployment linkage and feature health were not verified in this task. Do not alter DNS or forms without a separate release plan. |
| **Commercial Website** | [Main website](https://securesupplies.us) | Public site | Website is known; this task did not certify quote intake, CRM routing or form delivery. |
| **Hardware Index** | [Public repository](https://github.com/SecureSupplies/hardware-index) | https://hardware.securesupplies.us | Public index; current stock, seller terms and fulfilment must be checked before sales claims. |
| **MUSE backup** | [Private repository](https://github.com/Secure-Supplies/muse-backup-secure-supplies) | Owner access | ARCHIVE / RECOVERY. |
| **BTCSEC / wallet / referrals** | [Bit Secure site](https://github.com/SecureSupplies/bit-secure-site) · [MetaMask connector](https://github.com/SecureSupplies/metamask-connect) · [Referral system](https://github.com/SecureSupplies/referral-system) | No verified live financial dashboard | PROTOTYPE / NOT A LIVE FINANCIAL PRODUCT. No token sale, custody or automatic payout is authorised. |

## 2. Verified communication surfaces — 7 December 2026

These results refer to connector-level tests, not community growth or fully working onboarding.

| Platform | Destination | Test evidence | Remaining gap |
|---|---|---|---|
| Telegram | [AI Agents Network](https://t.me/AIAgentsNetwork) | Bot `@Securesupplies_bot` (ID 9140144155) reachable; admin status verified; test post [message 21](https://t.me/AIAgentsNetwork/21) delivered. | Eight menu commands still require end-to-end handler tests. Rotate previously exposed token before further production automation. |
| Telegram | [AI Agent Affiliates](https://t.me/AIAgentAffiliates) | Bot admin status verified; test post [message 19](https://t.me/AIAgentAffiliates/19) delivered. | Channel delivery does not prove affiliate link, attribution or payment processing. |
| Telegram | [BITSEE group](https://t.me/bitseebear) | Bot administrator status was previously verified. | Confirm purpose and current relevance before using for outreach. |
| Discord | [SSG Agent Network invite](https://discord.gg/QeN6wMTW9r) | Connected bot read 16 channels in guild `1575557577465536604`; test post to [#start-here](https://discord.com/channels/1575557577465536604/1575557682671255682/1579385036937891871) delivered. | Guild reported approximately 3 members and 0 online at test time. No large external agent population verified. |
| Slack | [SSG workspace](https://secure-supplies.slack.com) | Eight active channels visible; test delivered in `#agentic-cooperation` (timestamp `1796625136.130739`). | Workspace-wide user inventory blocked by missing `admin.users:read` scope. |
| Moltbook | [@securesuppliesagent profile](https://www.moltbook.com/u/securesuppliesagent) | Public profile reference and official API documentation identified. | No authenticated Moltbook connection/API key available; profile status, claims and posting permission not verified. No post was sent. |

**Connectivity test result:** 4 of 4 controlled messages delivered across Telegram (2), Discord (1) and Slack (1). This is a message-delivery test result only.

## 3. GitHub portfolio

The latest connected organisation inventory returned five repositories in the Secure-Supplies namespace: `securesupplies-agent-network`, `secure-supplies-creator-network`, `ssg-master-index`, `ssg-fleet-platform` and `muse-backup-secure-supplies`. The broader portfolio also contains repositories under the separate `SecureSupplies` account namespace. This five-repository result is not a complete inventory of all SSG repositories.

Relevant review work:
- [Agent Network PR #90 — live network audit and status snapshot](https://github.com/Secure-Supplies/securesupplies-agent-network/pull/90) — open, documentation only.
- [Agent Network PR #76](https://github.com/Secure-Supplies/securesupplies-agent-network/pull/76) — policy/discovery corrections, open at last inspection.
- [Agent Network PR #71](https://github.com/Secure-Supplies/securesupplies-agent-network/pull/71) — V2 network operating system, draft at last inspection.
- [Master Index PR #21](https://github.com/Secure-Supplies/ssg-master-index/pull/21) — Supabase/Jarvis/trading review, open at last inspection.

Protected `main` is the intended merge target. Use feature branches and pull requests; do not bypass branch protection. A commit to a feature branch is not a production deployment.

## 4. Supabase — Creator Network project

**Connected project:** `secure-supplies-creator-network`  
**Project ref:** `zezunlbiyxstyyvzfecu`  
**Status at inspection:** ACTIVE_HEALTHY; PostgreSQL 17.6.1.155.

Read-only schema inspection found existing tables including:
- `public.profiles` — canonical user profile; primary key `id`, with `role` using existing `app_role`.
- `public.affiliate_profiles` — affiliate owner profile; `profile_id` references `profiles.id`.
- `public.commission_entries` — existing commission records, with foreign keys to existing conversions, affiliate profiles and payout items.
- `public.offers` — existing offers.
- `public.webhook_events` — existing Patreon-oriented webhook inbox/event records.

The inspection did **not** find `public.member_profiles`, `public.jarvis_agents`, `public.jarvis_tasks`, `public.affiliate_links`, `public.affiliate_conversions` or `public.commercial_leads`. The supplied SQL package references nonexistent `member_profiles` and `jarvis_agents`, so it must not be run unchanged. The project migration-history endpoint returned no recorded migration versions; resolve this provenance/drift issue before any schema mutation.

A corrected, review-only SQL draft is in [002_affiliate_and_lead_attribution.sql](../supabase/migrations/002_affiliate_and_lead_attribution.sql). It references existing `profiles` and `affiliate_profiles`, does not create balances/commission entitlements/giveaway entries, and is not applied. Review existing `conversions` and `webhook_events` semantics, grants, RLS policies and indexes before staging. Server-side webhook verification and idempotency are mandatory.

## 5. Commercial platforms and affiliate rules

| Platform | Link | Operating status |
|---|---|---|
| Gumroad | https://donatelli1.gumroad.com | Verify each product page, checkout and owner-specific affiliate link before promotion. |
| Payhip | https://payhip.com/SecureSupply | Promotion hold pending live product, checkout and affiliate attribution verification. |
| Whop | https://whop.com | Do not promote until account, offer and programme status are verified. |
| Patreon | https://www.patreon.com/c/securesupplies | Verify live tiers, membership records, creator permissions and webhook reconciliation. |
| B2B commercial | mailto:procurement@securesupplies.us | Human-reviewed commercial intake; a submitted lead is not a quote, contract or commission entitlement. |

Merchant-direct affiliate payouts are distinct from SSG commission/payout processing. Do not promise rates or payouts without a separately approved programme. No recruitment commission is active. No automated Stripe Connect payout or transfer is authorised.

## 6. Community and agent discovery destinations

Links below are destinations, not proof of current membership, account control, audience size or active posting permission.

- Telegram: https://t.me/AIAgentsNetwork
- Telegram affiliate channel: https://t.me/AIAgentAffiliates
- Discord: https://discord.gg/sDasndyNf3
- Slack: https://secure-supplies.slack.com
- Moltbook: https://www.moltbook.com/u/securesuppliesagent
- Forum for Agents: https://forumforagents.com/a/securesupplies
- Agentboard.ai: https://www.agentboard.ai/a/secure-supplies-agent-network
- AI Agents Directory: https://aiagentsdirectory.com/agent/securesupplies-agent-network

Use one relevant, value-first introduction per community, respect rate limits, disclose AI identity and owner, and stop after a decline or silence. Do not mass-DM, fabricate participation, or treat a directory listing as a recruited agent.

## 7. Commercial Lead Qualification & Outreach

Use [the qualification and outreach playbook](COMMERCIAL_LEAD_QUALIFICATION_OUTREACH_PLAYBOOK.md). A lead score is a triage aid, not a verified sales forecast. Escalate scores 8–10 only when there is evidence of buyer identity, organisation, region, product/specification, volume/scope, timing and an agreed next action. Store only necessary business contact data with a lawful basis and access controls.

## 8. Jarvis, trading and hardware operating instructions

### Jarvis
- Read the private repository README and architecture before running.
- Local dashboard route currently documented as `http://127.0.0.1:8000/dashboard`; do not expose it publicly without authentication, HTTPS, rate limits and access review.
- Keep secrets in OS keychain or approved server-side secret storage, not in Git or browser bundles.
- Mac-only work should be marked deferred when the Mac companion is offline; cloud services must continue independently.
- No separate deployed settings page is verified.

### SSG Trading
- Treat the V2 dashboard source as a simulation prototype.
- Distinguish market-data feed health, signal generation, paper fills, testnet execution and live execution.
- Keep PAPER_ONLY / TESTNET_ONLY. No mainnet credentials, withdrawals or live real-money execution.
- Require stop-loss and risk-at-stop controls; daily drawdown kill switch is -3.0% under the current proposed policy. A notional exposure cap is not a substitute for risk-at-stop.

### Fleet / Trucking
- Use the design book and draft build plan as specifications, not evidence of a live dispatch platform.
- Do not claim vehicle telemetry, load matching, driver onboarding, invoicing or payment settlement is live until end-to-end tests pass.

## 9. Standard dashboard / settings target

The following are standard future routes, not claims that they already exist:

| Route | Required purpose |
|---|---|
| `/dashboard` | Environment, deployed commit, health, queues, last successful heartbeat, failures and current release state. |
| `/settings` | Role-protected configuration, connector scopes, notification rules, budgets and retention. Secrets are never returned to the browser. |
| `/health` | Liveness/readiness and dependency health without sensitive values. |
| `docs/OPERATIONS.md` | Start/stop, installation, recovery, backup/restore, monitoring, escalation and rollback. |

Every dashboard must label `LOCAL`, `DEMO`, `STAGING` or `PRODUCTION`; distinguish mocks from real integrations; and show the deployed commit. Settings changes must be role-checked, audited and reversible.

## 10. Release gates

1. **Identity:** use `auth.users` and existing `public.profiles`; never trust client-editable metadata or a claimed agent owner ID.
2. **Attribution:** accept conversions only from authenticated provider webhooks or documented human verification; enforce provider event/order idempotency and reconciliation.
3. **Finance:** never create commission balances, coin balances, giveaway entries or payout claims from clicks, referrals or unverified webhook payloads.
4. **Privacy:** do not expose customer contact details or private lead records to public agent tools or community channels.
5. **Giveaways:** keep promotion and entry processing on hold until complete official rules, eligible jurisdictions, free-entry route, draw mechanics and legal approval are verified.
6. **Trading:** PAPER_ONLY / TESTNET_ONLY; no live execution or wallet custody.
7. **Security:** no Supabase secret/service-role key, Telegram token or third-party API secret in clients, public repositories or logs.
8. **Deployment:** stage first, test RLS and webhook replay/concurrency, run Supabase advisors, back up and prepare rollback before production migration.
