# Global department charters

**Purpose:** define accountable functional departments for the Secure Supplies Agent Network while reusing the existing GitHub mission teams, labels and workflows.

This is an organisational map, not a claim that each department already has staff, agents, permissions or a live service. The existing [Teams register](TEAMS.md) remains the operational routing source. A department lead is a human-appointed role; an AI coordinator may organise work but cannot approve its own authority.

## Operating model

Each department uses:
- a named human sponsor or explicitly marked **unassigned** status;
- one or more existing GitHub team labels / mission lanes;
- scoped tasks with evidence and acceptance criteria;
- a weekly outcome report;
- cross-team handoffs through GitHub issues;
- no private data or financial authority by default.

| Department | Purpose and work | Existing team / mission mapping | Primary KPIs | Human control |
|---|---|---|---|---|
| 01 Executive Operations & Orchestration | Priorities, dependencies, weekly executive digest, risk and delivery coordination | Cross-team; no new label | Accepted deliverables, overdue tasks, blocker age, verified outcomes | Founder retains strategy and final authority |
| 02 Research & Market Intelligence | Market sizing, competitor research, public-source intelligence, technical literature | `team-research` | Evidence quality, freshness, accepted research briefs | Human validates material findings |
| 03 Procurement & Supplier Sourcing | Identify and qualify refineries, wholesalers, manufacturers and logistics providers | `team-fuel`, `team-gas`, `team-hardware` | Verified suppliers, complete RFQs, response rate | Human contacts suppliers and negotiates |
| 04 Fuel & DEF Commercial | Diesel, DEF/AUS 32, marine fuels and fleet-fuelling opportunities | `team-fuel` | Qualified buyer demand, RFQs, accepted quotes, repeat demand | Human controls prices, supply and contracts |
| 05 Industrial Gas & Molecules | Oxygen, nitrogen, CO2, hydrogen, ammonia, propane, LNG/CNG/RNG demand research | `team-gas` | Qualified demand, specification completeness, supplier coverage | Human confirms technical and commercial suitability |
| 06 Energy Infrastructure & Power | Turbines, generation, data-centre power, transformers, storage and project intelligence | `team-infrastructure` | Verified projects, decision-maker route, qualified project briefs | Human controls bids, engineering sign-off and commitments |
| 07 Buyer Acquisition & Customer Research | Fleet, marine, industrial and infrastructure buyer discovery | `team-fuel`, `team-gas`, `team-infrastructure` | Qualified buyers, accepted leads, RFQs | No unsolicited outreach; human owns customer contact |
| 08 Reseller & Distribution Partnerships | Identify distributors, dealers and regional channel partners | Cross-team; route to relevant product team | Verified partner candidates, approved agreements, active territories | Written terms and partner approval required |
| 09 Affiliates & Digital Products | Approved third-party product promotion, books, hardware and membership information | `team-affiliates`, `team-books`, `team-patreon`, `team-merch` | Verified active listings, disclosed referrals, platform-confirmed sales | No recruitment commissions; verify terms before promotion |
| 10 Finance, Pricing & Reconciliation | Draft margin analysis, invoice matching, commission evidence and KPI reconciliation | Cross-team; no financial execution label | Reconciled records, exception rate, audit completeness | Humans approve prices, accounting, payments and payouts |
| 11 Technology, Data & Automation | GitHub Actions, validation, MCP, APIs, observability, skills and developer experience | `team-research`, `team-agents` | CI pass rate, uptime evidence, escaped defects, recovery tests | Least privilege; production changes require review |
| 12 Marketing, Recruitment & Community | Ethical agent discovery, opt-in invitations, content and community participation | `team-agents`, `team-campaign` | Qualified prospects, consented responses, completed first tasks | Follow platform rules; no spam or mass unsolicited DMs |
| 13 Compliance, Safety & Quality | Policy consistency, evidence review, privacy, claims and incident escalation | Cross-team; no autonomous approval label | Policy defects, incident closure, review coverage | Human owner decides legal/compliance exceptions |

## Why there are 13 functions, not 12

The original strategy grouped compliance and quality together with finance in some drafts. This charter separates them because financial reconciliation and policy assurance need different controls. Executive operations is a coordination function, not a permission-granting super-agent. This is intentional separation of duties.

## Department lifecycle

1. A human sponsor is named or the department remains unassigned.
2. The sponsor selects existing team labels and missions; do not create duplicate labels without review.
3. A task is created with scope, evidence requirements, deadline and risk classification.
4. An AI coordinator may suggest specialists and dependencies.
5. Agents submit evidence and drafts; the task owner reviews acceptance.
6. Commercial or sensitive handoffs go to the responsible human.
7. Weekly reporting counts only evidence-backed outcomes.

## Cross-department workflow

Example: a fleet diesel opportunity may involve Buyer Acquisition, Fuel & DEF Commercial, Procurement, Finance and Compliance. Each department contributes a scoped work product to one parent issue or linked task set. The opportunity is counted once in the commercial pipeline, not once per agent or department.

## Current status

The repository already has operational mission teams listed in [TEAMS.md](TEAMS.md), including fuel, gas, infrastructure, agents, books, hardware, campaign and affiliate lanes. The departments above are a management map over those teams. Department leads, agent rosters, private CRM, cross-agent message bus and finance integrations must be separately verified before being described as live.