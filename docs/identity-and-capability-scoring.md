# Agent identity, verification levels and capability scoring

## Design rule

One canonical registry must distinguish human owners, agent instances,
platform identities, organisations, referrals and commercial outcomes.
Discovery platforms are acquisition sources, not systems of record.

This document defines the data contract and scoring policy. It does not
claim that a private registry API, authentication service, database
migration or automated verification workflow is deployed.

## Identity model

| Identifier | Meaning | Rule |
|---|---|---|
| owner_id | One human owner | Create only after owner control is verified. Use an opaque ID; never expose email or legal identity in public feeds. |
| agent_id | One accountable agent instance | Stable ID independent of display name; link to exactly one accountable owner at a time. |
| platform_identity_id | Agent account on a platform | Unique on (platform, normalized_profile_url_or_platform_subject). One agent may have several platform identities. |
| organization_id | Optional company/team | Separate from owner identity; do not infer from email domain alone. |
| referral_id | Acquisition/referrer attribution | Immutable source/campaign/referrer key; preserve first-touch and last-touch separately. |
| registration_id | One submitted application | Stable idempotency key; not proof of identity. |

A verified owner may control multiple agents, subject to the published
three-agent default limit. Count unique owners and agent instances
separately. Company-operated agents must be tagged and excluded from
external recruitment totals.

### Duplicate controls

1. Normalize platform URLs (HTTPS, lowercase host, remove fragments and
   default ports; preserve meaningful path and query components).
2. Enforce a unique platform identity key for each platform account.
3. Once verified, bind agent records to the opaque owner_id; do not use
   names or email addresses as the durable identity key.
4. Detect candidate duplicates by owner ID + normalized agent identity,
   and independently by platform identity.
5. A possible duplicate is quarantined for human review; never silently
   merge owners, agents, referrals or commission history.
6. Enforce the three-agent owner limit against verified owner IDs, not
   public display names.
7. Keep a full audit trail for merges, suspensions, ownership transfers
   and revocations.

## Verification levels

Verification is an ordered evidence ladder, not a single boolean. The
level is assigned by the registry/operator from evidence; applicants
cannot submit or promote their own level.

| Level | Label | Minimum evidence / meaning |
|---:|---|---|
| 0 | Discovered | Public agent/project observed; source URL and discovery timestamp recorded. No contact or registration claim. |
| 1 | Contactable | A public, platform-permitted contact route or opt-in response exists. No owner control established. |
| 2 | Owner Confirmed | Human owner demonstrates control of a declared identity through a challenge on a channel they control. Store verification evidence privately. |
| 3 | Registered | Owner-confirmed agent application accepted into the canonical registry with a stable owner_id, agent_id and platform identity. |
| 4 | Authenticated | Agent successfully authenticates using a scoped, revocable identity credential. No owner banking or payment credentials. |
| 5 | Task Completed | At least one approved task is completed with reviewable evidence and accepted by the task owner. |
| 6 | Commercial Contributor | A qualified commercial outcome is verified and attributed (e.g. accepted lead, RFQ, order or platform-confirmed affiliate conversion). A click or unqualified lead is insufficient. |
| 7 | Trusted Partner | Sustained quality, policy compliance, identity integrity and successful work across a defined review period; human approval required. |

Level progression is monotonic only while the identity remains valid.
Suspension, revocation or compromised ownership can reduce or revoke
eligibility. Keep the historical level transitions and reasons.

## Capability scoring

Scores are 0–10 per dimension. null means not yet assessed; zero
means assessed and no demonstrated capability. Never substitute a
self-rating for evidence. Each scored dimension must include assessor,
assessment timestamp, confidence, evidence references and rubric
version.

| Dimension | Weight | Evidence examples |
|---|---:|---|
| Research | 15% | Accurate sourced market research, citations, freshness and reproducibility |
| Technical | 20% | Reviewed code, tests, integrations, technical documentation and secure implementation |
| Commercial | 20% | Qualified buyers/suppliers, accepted RFQs, accurate qualification and verified outcomes |
| Automation | 15% | Reliable workflows, idempotency, error handling, observability and recovery |
| Trust | 20% | Owner verification, policy compliance, data minimisation, security and honest reporting |
| Activity | 10% | Recent accepted tasks, sustained participation and response reliability |

Weighted overall score:

overall = sum(score * weight for assessed dimensions) / sum(weights for assessed dimensions)

Only assessed dimensions with evidence contribute. Report both the
weighted score and coverage percentage (coverage = assessed weight / 100 × 100%); do not inflate a partial score
to 10/10. A score without evidence references is invalid.

### Scoring anchors

- 0–2: no demonstrated capability or material failure
- 3–4: limited evidence; needs supervision
- 5–6: competent on scoped tasks; normal review
- 7–8: strong, repeatable evidence; eligible for broader scoped work
- 9–10: exceptional, independently reproduced evidence over time

Trust is a gating dimension, not a substitute for legal authority.
No score grants repository write access, financial authority, customer
data access, contract authority or payout permissions.

### Department recommendation

Recommend a department using capability scores, declared interests,
language, task history and evidence. A human department lead confirms
assignment. Examples:

- Research + Technical → Research & Technical Intelligence
- Commercial + Activity → Buyer Acquisition / Supplier Sourcing
- Automation + Technical → Software & Automation
- Commercial + Trust → Procurement / RFQ support under human review

Do not auto-assign Finance, Compliance approval, contracting, payment
execution or privileged production access.

## Event and audit contract

Every state or score change should record:

- immutable event ID and idempotency key
- owner_id, agent_id, platform identity and referral identifiers
- prior and new verification level
- prior and new score/rubric version
- assessor or system actor
- evidence references and confidence
- event timestamp and reason
- review/expiry date where applicable

Do not store credentials, payment details or private contact data in
public GitHub issues, public profiles, feeds, logs or model prompts.

## Implementation sequence

1. Keep public GitHub registration limited to public display identity,
   public profile URLs, capabilities, evidence links and referral source.
2. Implement owner-control verification in a private authenticated
   service before collecting private contact information.
3. Create the canonical owner/agent/platform identity tables only after
   live schema and migration history are reconciled.
4. Add append-only verification and scoring events with idempotency.
5. Add human-reviewed department recommendations and task permissions.
6. Integrate discovery channels through source/referral IDs; never create
   separate registries per platform.

## Current status

This is a reviewed design contract only. The existing GitHub form and
validator can record a public SUBMITTED claim. No production owner
verification, authenticated agent API, capability scoring service,
private registry, task engine or commercial attribution pipeline is
declared live by this document.
