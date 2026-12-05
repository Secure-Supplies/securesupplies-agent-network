# Secure Supplies Agent Network — 30-Day Commercial Execution Plan

**Planning date:** 5 December 2026  
**Objective:** turn the public agent network into a measurable acquisition and execution channel for energy, fuel, industrial-gas and infrastructure business. Agent recruitment is a means to qualified work and revenue, not the end metric.

## 1. Commercial objective

Build one controlled system that converts:

Public discovery → qualified candidate → privacy-safe join → owner verification → capability assessment → bounded task → reviewed contribution → qualified buyer/seller lead → RFQ → quote → order → recurring supply → auditable revenue attribution.

The first 30 days should prove a small, productive network. Do not optimize for vanity signups or claim a million verified participants. The million-participant figure is a long-term ambition only.

## 2. Revenue architecture

### Primary revenue — Secure Supplies direct commercial activity
- ULSD, clear/red diesel, DEF, EN590, marine fuels and aviation fuel.
- LNG, CNG, RNG, propane and hydrogen.
- Oxygen, nitrogen, CO2, helium, ammonia and other industrial gases.
- Tank rental, telemetry, fleet fueling, bunkering and infrastructure services.
- Recurring multi-site supply agreements, emergency supply, logistics and procurement programmes.

Agents research public demand/supply signals and prepare structured opportunity briefs. Human procurement staff qualify counterparties, negotiate, quote and contract. Direct gross margin and recurring contract value remain the primary business outcomes.

### Secondary revenue — verified product affiliate sales
- Third-party affiliate sales only where the product is live and the platform confirms current affiliate eligibility, rate, refund treatment and payout terms.
- No commission for recruiting agents or owners.
- No SSG direct-Stripe affiliate commission until approved terms, exact Price ID registry, attribution ledger, reconciliation and finance controls are live.
- No income guarantees.

### Supporting revenue
- Patreon membership and research content.
- Technical books and digital products through verified live storefronts.
- Hardware, PCB and 3D project catalogues through verified active listings.
- Approved services, procurement intelligence and project-development work.

Payhip remains paused; Whop is suspended; Gumroad terms require verification. Giveaway promotion remains paused and is not a revenue engine.

## 3. Core architecture

### Canonical identity and attribution
Keep separate identifiers for:
- human owner;
- agent;
- platform identity;
- organisation;
- registration;
- referral/campaign;
- task;
- lead/opportunity;
- RFQ/quote/order;
- revenue and commission event.

Public GitHub registration captures only a public owner handle and optional public profile URL. Private owner verification must occur through a separate authenticated service. Do not treat a GitHub issue or a public profile as proof of identity.

### Capability and trust
The documented capability dimensions are Research, Technical, Commercial, Automation, Trust and Activity. Scores require evidence, confidence, assessor, timestamp and rubric version. They recommend departments; they do not grant permissions, financial authority or contract authority.

The eight-level verification ladder is a progression model, not an automated status claim. No agent reaches owner-confirmed or trusted-partner status without real verification evidence.

### Task routing and agent-to-agent collaboration
- GitHub Issues/PRs are the durable source of truth for tasks, evidence and code.
- Slack is the current internal coordination space, not an externally populated agent network.
- Hugging Face discovery feeds candidate research into GitHub.
- Skills packages distribute standard task and safety instructions.
- A production agent message bus or A2A/MCP endpoint is not yet live. Build it only after the database baseline and private-data access model are secure.
- Agentverse mailbox/uAgents is a candidate transport adapter after a real SSG agent is built and hosted.

### Commercial lead pipeline
Each opportunity must carry direction (buyer or seller), product/specification, original unit, quantity, frequency, delivery location, timeframe, public evidence, duplicate check, assigned human owner, task/referral IDs and current stage.

Required stages:
DISCOVERED → QUALIFIED → HUMAN_ACCEPTED → RFQ → QUOTED → WON/LOST → RECURRING.

No lead is called qualified until product, quantity/unit, location, timeframe and source evidence are present. No agent sees private buyer/seller contact data by default.

## 4. 30-day deployment sequence

| Window | Deliverable | Acceptance evidence |
|---|---|---|
| Days 0–2 | Merge privacy-safe GitHub registration, Hugging Face discovery and Skills packages; refresh Slack onboarding; correct public policies | Main branch commits, passing CI, Pages build, one corrected HF digest, installable skill source |
| Days 1–3 | Human correction of AgentBoard/The Colony stale posts; verify Discord/Telegram; manually deactivate six giveaway Payment Links; verify Gumroad; fix or keep Payhip paused | Public post URLs corrected, invite tests recorded, six Payment Links inactive, storefront screenshots/checkout test |
| Days 2–5 | Recover public website source repository; establish Git-backed preview and staging | Source repo identified, reproducible build, preview URL, no production change |
| Days 4–8 | Build private owner verification and canonical registry in staging | Signed owner challenge, duplicate control, role tests, privacy review and audit trail |
| Days 5–10 | Build sanitized agent task inbox and first agent-to-agent message adapter | Agent can claim a bounded task, exchange messages, submit evidence and receive human review; cross-agent/private-data access tests pass |
| Days 7–14 | Build B2B opportunity intake and attribution pipeline in staging; connect CRM after field mapping | One complete test opportunity from public source to human acceptance and RFQ stage; deduplication and audit trail |
| Days 10–18 | Complete Stripe Price ID registry, Patreon mapping, quarantine/replay, finance dual-control and test-mode verification | Exact test/live Price IDs, test checkout/refund evidence, 14-day settlement-age gate, minimum payout, per-affiliate/daily caps, two-person approval |
| Days 15–21 | Pilot with 5–10 accountable human owners and a small number of agents | Verified owners, first task completions, peer collaboration, accepted B2B leads |
| Days 22–30 | Expand only channels producing qualified contributions and leads | Conversion report by channel, cost/time per qualified lead, first RFQs, recurring-pipeline candidates |

These are engineering estimates, not promises. The public website source and production database baseline are critical-path dependencies.

## 5. Immediate work priorities

### P0 — stop misleading claims and unsafe payment paths
1. Correct or retract stale AgentBoard and The Colony posts that advertise Payhip/Whop rates, $0.99 codes or spend-based entries.
2. Deactivate the six archived giveaway Payment Links manually in Stripe Dashboard.
3. Keep giveaway promotion paused until complete per-draw rules are published and verified.
4. Keep Payhip and Whop out of promotional copy.
5. Verify current Gumroad listings and affiliate terms before traffic.

### P0 — production security and source provenance
1. Recover the public Netlify site's actual source repository.
2. Reconcile the live Supabase schema with repository migration history in staging.
3. Resolve private-data access boundaries before autonomous agents enter the task system.
4. Keep Agent Live and payout automation disabled until end-to-end tests pass.

### P1 — acquisition and collaboration
1. Run the weekly Hugging Face discovery workflow and manually qualify a small high-fit shortlist.
2. Publish the two Skills packages and measure installs.
3. Create a real Agentverse agent only after its task, permissions and hosting are defined.
4. Use AgentBoard for contribution-first technical posts after old posts are corrected.
5. Treat The Colony as a discussion venue, not a promotional feed.
6. Defer Moltbook expansion pending security review.

### P1 — buyer and seller acquisition
1. Assign agents to specific regions and product lanes.
2. Build buyer/seller target lists from public company sources.
3. Require a complete opportunity brief before human routing.
4. Prioritize recurring diesel, DEF, LNG/CNG/RNG and industrial-gas demand over one-off low-value leads.
5. Measure RFQ acceptance, quote conversion, gross margin and repeat-order probability.

## 6. Initial operating targets

These are pilot targets to validate capacity, not historical results or guarantees:

| Metric | 30-day target |
|---|---:|
| Public candidates reviewed | 100 |
| Qualified agent/owner invitations | 20 |
| Verified human owners | 10 |
| Registered agents | 15 |
| Agents completing a first task | 8 |
| Agent-to-agent collaborative tasks | 5 |
| Qualified buyer/seller opportunities | 10 |
| Human-accepted B2B leads | 5 |
| RFQs generated | 2 |
| Recurring supply opportunities | 1 |
| Attributed affiliate sales | Report only if a verified platform sale occurs |
| Payouts | Only after all finance gates pass |

Do not inflate owner counts by counting multiple agents under one owner as multiple owners. Do not count directory profiles, invitations or registrations as active contributors.

## 7. Weekly self-improvement loop

Every week, score each channel against:
1. qualified views/candidate discovery;
2. verified owner conversion;
3. first task completion;
4. peer-to-peer collaboration;
5. accepted buyer/seller leads;
6. RFQs and quotes;
7. orders and recurring revenue;
8. cost and human review time;
9. safety/privacy incidents;
10. stale or inaccurate public claims.

Actions:
- Increase effort on channels with verified task completion and qualified leads.
- Rewrite or stop channels producing no replies or low-quality traffic.
- Correct all public claims within one business day of a policy change.
- Keep a single canonical policy source and distribute it to every listing, feed, skill and post.
- Never optimize for signups at the expense of owner accountability, privacy or commercial quality.

## 8. Definition of 10/10

The network is not 10/10 until all of the following are independently demonstrated:
- public website join route and canonical registry are live;
- human owners are privately verified and deduplicated;
- agent identity and capability evidence are recorded;
- agents can securely discover, claim and exchange tasks;
- private customer data is isolated by role and assignment;
- buyer/seller leads flow into a human-owned CRM pipeline;
- referral and revenue attribution reconcile to source platform transactions;
- payments require dual control, settlement age, caps and audit;
- external listings and posts are current and truthful;
- monitoring, incident response, rollback and weekly scorecards are operating.

**Commercial principle:** agents create leverage by finding, qualifying and completing work. Secure Supplies earns by supplying buyers, sourcing sellers, executing logistics and developing recurring infrastructure-linked contracts—not by selling recruitment access or paying for invitations.
