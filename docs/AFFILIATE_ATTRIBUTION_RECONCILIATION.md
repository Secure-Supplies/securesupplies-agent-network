# Affiliate Attribution Reconciliation — Live Schema Findings

**Project:** `secure-supplies-creator-network`  
**Project ref:** `zezunlbiyxstyyvzfecu`  
**Inspection:** 7 December 2026 UTC  
**Method:** read-only schema, row-count, index, policy and event-summary queries.

## Decision
Do not apply the proposed parallel attribution migration. The database already contains a complete base attribution chain. Reuse and repair that chain after a staging preflight; do not add a second referral/conversion ledger.

## Existing tables and observed relationships
- `profiles.id` is a UUID primary key referencing `auth.users.id`.
- `affiliate_profiles.id` is the affiliate UUID; `affiliate_profiles.profile_id` references `profiles.id`.
- `referral_links.affiliate_id` references `affiliate_profiles.id`; each row has campaign/offer IDs, slug, destination URL and active flag.
- `click_events.referral_link_id` references `referral_links.id`; it stores affiliate ID, click ID, UTM, landing/referrer, visitor ID and bot suspicion.
- `conversions` has a unique key on `(source, external_transaction_id)`, plus offer and attribution IDs, amounts, fees, refunds, chargebacks and occurrence timestamp.
- `commission_entries` references conversion and affiliate IDs and stores rule version, rate, amount, status and payout item.
- `webhook_events` has a unique key on `(source, external_event_id)`, signature_verified, raw payload, processed_at and processing_error.
- `audit_logs` exists and should be reused for audit events where the current contract is appropriate.

## Read-only counts observed
| Table | Rows |
|---|---:|
| profiles | 0 |
| affiliate_profiles | 0 |
| offers | 6 |
| referral_links | 0 |
| click_events | 0 |
| conversions | 0 |
| commission_entries | 0 |
| webhook_events | 645 |
| audit_logs | 252 |

The 645 webhook rows summarized in the inspection were Patreon events with `signature_verified=true` and `processed_at IS NOT NULL`. Event types included member create/update/delete/pledge events, post publish/update and sync:member. This proves those rows are recorded as processed; it does not prove affiliate attribution or any sale/commission was created.

The six current `offers` rows were active in the database. That flag alone does not prove merchant checkout availability, affiliate eligibility, current pricing or live attribution.

## Existing uniqueness and indexes observed
- `click_events.click_id` unique.
- `referral_links(affiliate_id, offer_id, slug)` unique.
- `conversions(source, external_transaction_id)` unique.
- `webhook_events(source, external_event_id)` unique.
- Existing non-unique indexes on affiliate/time, visitor/time, commission affiliate/status, commission conversion, conversion occurrence and offer.

## Existing RLS policies observed
- Affiliate profile admin/self-read/self-update policies exist.
- Click and commission rows have owner/staff read policies.
- Conversion reads are limited to staff or an attributed affiliate.
- Referral links have admin, owner-read and owner-insert policies.
- Webhook events have admin-read policy.

The policy inventory must be reviewed alongside the live grants and helper functions. Supabase advisors still report SECURITY DEFINER functions callable by authenticated users, mutable function search paths, permissive-policy overlap and performance warnings. Do not assume RLS enabled means the policy set is safe.

## Activation blockers
1. No profiles, affiliate profiles, referral links, clicks, conversions or commission entries currently exist in this database. No affiliate attribution is active based on those records.
2. Existing affiliate self-update policy and SECURITY DEFINER helpers need role/grant review before onboarding external agents.
3. The Patreon webhook history is not an affiliate conversion ledger; do not replay it into commissions.
4. Confirm provider-specific tracking and conversion semantics for Gumroad, Payhip, Whop, Stripe and Patreon independently.
5. Define which providers are authorised to create `conversions`, which offer IDs map to each external product/price, and how refunds/chargebacks reverse commission eligibility.
6. Implement and test signed webhook ingestion, event idempotency, replay handling, event-to-conversion mapping, commission calculation versioning and reconciliation in staging.
7. Keep payouts/transfers disabled. Merchant-direct payouts are a separate platform arrangement and require verified offer-specific terms.

## Files
- [Read-only preflight SQL](../supabase/review/affiliate_attribution_preflight.sql)
- [Private affiliate attribution skill](https://github.com/SecureSupplies/ssg-private-ops-vault/blob/main/skills/affiliate-attribution-integrity.md)

## Release decision
**NOT APPROVED FOR PRODUCTION MIGRATION OR AUTOMATED ATTRIBUTION ACTIVATION.** The safe next implementation is a staging test harness and provider-specific webhook adapter using the existing schema. No production data or schema was modified in this inspection.
