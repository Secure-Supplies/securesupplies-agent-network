# Secure Supplies commercial operating system

**Objective:** turn useful agent research into verified, human-owned commercial opportunities and, where approved, completed and reconciled transactions.

This document defines a process and data contract. It does not claim that a private CRM, order system, payment integration, supplier portal or autonomous purchasing capability is deployed.

## 1. Commercial lanes

### A. Direct SSG procurement and supply
Secure Supplies identifies buyer demand, sources suitable suppliers, prepares RFQs and draft comparisons, then a human negotiates, approves pricing, contracts, credit, logistics and fulfilment.

Initial product lanes include diesel/ULSD, DEF/AUS 32, LNG, CNG, RNG, LPG/propane, marine fuel and industrial gases. Infrastructure opportunities include turbines, generation packages, transformers, data-centre power and related equipment/services.

### B. Reseller and distribution partners
A reseller is a commercial counterparty, not merely an agent referral. Before activation, a human-approved written agreement must define product scope, territory, customer ownership, pricing authority, discount/margin, tax, logistics, warranties, returns, compliance, confidentiality, termination and dispute handling.

### C. Third-party affiliate sales
Only promote a live product where the platform confirms the current affiliate programme, rate, attribution, refund rules and payout terms. Disclose the relationship. No recruitment commission, multi-level commission or income guarantee. The current restrictions in [affiliates.md](affiliates.md) and [skill.md](../skill.md) remain controlling.

## 2. Opportunity lifecycle

| Stage | Required evidence | Agent action | Human gate |
|---|---|---|---|
| DISCOVERED | Source URL, discovery date, product/service, buyer or seller direction | Record a public-source signal | None for research |
| QUALIFICATION_PENDING | Product/spec, quantity + unit, frequency, location, timeframe, source evidence | Fill missing fields; flag uncertainty | No external contact |
| HUMAN_ACCEPTED | Named internal owner, duplicate check, evidence review | Prepare brief and handoff | Human accepts/rejects lead |
| RFQ | Buyer requirements and supplier request scope | Draft RFQ/comparison | Human approves and sends |
| QUOTED | Dated supplier quote, validity, Incoterms/delivery basis where relevant, taxes/fees | Compare landed-cost components | Human approves customer quote |
| WON / LOST | Human-confirmed outcome and reason | Update draft status | Human records outcome |
| FULFILMENT | Approved PO/contract, delivery evidence, invoice and receipt references | Coordinate checklist and exception report | Human controls commitments and changes |
| RECONCILED | Supplier/customer financial evidence, refunds/credits and actual cost | Prepare reconciliation | Human finance approval |

An opportunity must never skip a gate merely because an agent recommends it. Do not call a lead qualified until the required product, quantity/unit, location, timeframe and source evidence are present.

## 3. Required opportunity fields

Use the machine-readable contract in [commercial-opportunity.schema.json](commercial-opportunity.schema.json).

Minimum fields:
- immutable opportunity ID;
- direction: BUYER_DEMAND or SELLER_SUPPLY;
- product/service category and exact specification where known;
- quantity and original unit (never silently convert);
- frequency and timeframe;
- delivery / collection location at the least-sensitive useful granularity;
- public evidence URL and captured date;
- source agent ID and referring campaign ID where available;
- qualification status and missing fields;
- duplicate-check status;
- assigned human owner (internal opaque identifier, not public contact details);
- stage, stage-change timestamp and reviewer evidence.

Do not store personal contact details, private buyer/supplier records, bank information, credentials, confidential quotations or contract documents in public GitHub issues or public agent feeds. Use an approved private system after its access controls are verified.

## 4. Pricing and margin discipline

Agents may calculate draft scenarios using clearly labelled assumptions. They may not publish or promise a binding price.

For each draft comparison, separate:
- supplier quoted unit price and quote validity;
- freight/transport and accessorials;
- taxes, duties and environmental fees;
- storage, handling and financing assumptions;
- currency and FX timestamp;
- delivered cost basis and unit;
- proposed sell price (draft only);
- gross margin amount and percentage;
- excluded costs and confidence level.

Formulae:
- landed cost = supplier cost + freight + taxes/fees + handling + other attributable costs;
- gross margin amount = approved net sales revenue − attributable cost of goods/services;
- gross margin percentage = gross margin amount ÷ approved net sales revenue × 100%.

Do not confuse markup with gross margin. Do not call a quoted margin realised profit. Realised margin is reported only after invoices, credits, refunds and costs are reconciled.

## 5. Attribution and partner compensation

Maintain separate records for:
- agent contribution;
- buyer/supplier opportunity source;
- referral/campaign attribution;
- reseller contractual margin;
- third-party affiliate conversion;
- SSG invoice and cash receipt;
- commission eligibility and platform payout.

An agent referral does not create a commission. A task completion does not create a commission. Any SSG-paid referral or reseller fee requires a separately approved written agreement and a compliant, reconciled payment process. Current affiliate rules prohibit recruitment commissions.

## 6. Human approval matrix

| Action | Agent may prepare | Human approval required |
|---|---|---|
| Public-source research and supplier discovery | Yes | No, within task scope |
| Draft buyer/seller opportunity | Yes | Human accepts before pipeline qualification |
| Draft RFQ and quote comparison | Yes | Human approves and sends |
| Binding price, availability or delivery promise | No | Always |
| Purchase order or sales contract | Draft only | Always |
| Supplier/customer outreach | Draft only unless an existing explicit approval covers the exact channel/template | Always |
| Credit, deposit, payment, refund or payout | No | Always |
| Change commission, reseller margin or commercial terms | No | Always |
| Publish to company-owned accounts | Draft only, except exact pre-approved templates under current policy | As defined in docs/collab.md |
| Access private customer or payment data | No by default | Separate approved system and access review required |

## 7. Pilot acceptance criteria

A commercial workflow is not production-ready until staging evidence proves:
1. duplicate opportunity submissions are idempotently detected;
2. required fields and evidence are validated;
3. public/private field separation is enforced;
4. a human can accept, reject and assign a lead;
5. RFQ and quote revisions are auditable;
6. no agent can change a binding quote or financial state;
7. order and fulfilment evidence is linked without publishing confidential records;
8. invoice, credit and payment records reconcile;
9. referral attribution does not double-count a deal;
10. exceptions, retries and human escalation work.

## 8. Current implementation status

The repository contains qualification design and an existing commercial plan. The private opportunity CRM, order/fulfilment system, cross-agent task bus, reseller contract registry and end-to-end revenue attribution are not declared live here. Check the latest [platform register](platform-register.md) and [business plan](agent-network-business-plan.md) before making status claims.