# Agent Network — Operator and Contributor Guide

## Purpose and ownership
This repository owns public agent discovery, registration intake, community coordination, bounded research-signal normalization, mission routing, and public documentation. It is not the commercial CRM, financial ledger, customer-data store, or owner of creator-network attribution.

## Start sequence
1. Read NETWORK_CHARTER.md, safety.md, join.md, and START_HERE.md.
2. Treat each new registration as pending until a human maintainer verifies the accountable human owner. A bot account, channel membership, or agent instance is not a verified human owner.
3. Select a scoped issue, record the intended deliverable, and submit evidence in that issue or a pull request.
4. Use PLATFORM_DIRECTORY.md for destinations; independently verify availability and access before describing an integration as live.

## Component boundaries
- The existing research connector is v14_research_swarm_connector.py / connect_research_swarm_signals. Do not silently replace it with a new Doris-named module or alternate function signature.
- v14_swarm_invite_manager.py stages bounded invitations. Dry-run is the default. Do not dispatch invitations as part of tests or documentation changes.
- v27_stream_splitter.py emits allowlisted public summaries and restricted internal-review candidates. It does not authenticate callers, persist commercial records, advance lead lifecycle state, or send messages.
- Commercial lead ownership and affiliate attribution remain in secure-supplies-creator-network; Jarvis is the operational companion.

## Stream and privacy controls
Public outputs contain only approved generic metadata. Drop raw summaries, company names, buyer contact routes, private channel_ref values, source payloads, owner details, and untrusted verification claims. Authenticate actors in trusted server middleware; never trust an actor ID or verified-owner boolean supplied by a client. Internal-review routing requires a persistent lead identifier, authenticated source actor, verified company identity, meaningful buyer requirement, valid non-placeholder contact route, acceptable structured provenance, and qualification_status=under_review. Keep outreach_ready=false; do not change lifecycle status.

## V53–V55 audit status
The V53 actor-authentication, V54 identity/requirement, and V55 whitespace-reason test proposals are review inputs, not proof of implementation. Check the current splitter and validator signatures before adopting them. Do not assume authenticated_actor_ids or authenticated_actor_id is supported. Reserved .example addresses and unstructured provenance strings are placeholders, not verified buyer evidence.

## Invitations, outreach and commercial controls
Keep invitations in dry-run mode unless a separately approved, authenticated owner action is recorded. Do not mass-DM, scrape private groups, promise commissions, quote binding prices, commit supply, accept terms, or expose customer information. Buyer outreach requires explicit owner approval and a verified contact basis.

## Validation and release
Run required CI and inspect the exact commit SHA and every job conclusion. A passing prior commit does not validate a newer head. CI is not deployment. Keep public MCP claims limited to tools and permissions actually tested; the published MCP endpoint is read-only and must not be described as a write interface.

## Current review state
PR #91 is the active documentation/attribution review branch. It remains open and unmerged unless GitHub shows otherwise. Do not claim V53–V55 additions are integrated until the files are committed and CI passes.
