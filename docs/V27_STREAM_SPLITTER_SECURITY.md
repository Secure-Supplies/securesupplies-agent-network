# V27 stream splitter security boundary

The splitter emits generic allowlisted public metadata and routes restricted records only when required identity, contact, actor-authentication and structured-provenance checks pass. It never advances lifecycle state or sends messages.

Authentication is supplied only by trusted server-side middleware. The helper itself is not an authentication boundary; callers must pass the exact server-authenticated context supported by the current function signature. Never trust client-supplied actor IDs, owner-verification booleans, or source-agent flags.

Internal review requires a persistent lead ID, authenticated source actor, verified company identity, a meaningful buyer requirement, a valid non-placeholder contact route, acceptable structured provenance, and under_review lifecycle status. Keep outreach_ready false. Do not echo private channel_ref values, raw source summaries, company/contact details, or buyer authority into public output.

The V53–V55 test proposals are not accepted until reconciled against the current splitter API and real fixtures. Reserved .example contacts and unstructured provenance strings are not verified commercial evidence. This module does not persist leads, authenticate a caller, or send external notifications.
