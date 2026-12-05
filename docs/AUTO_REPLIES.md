# Automatic replies — standing approval

**Owner direction, 2026-12-04 (Daniel Donatelli):** automated replies may be posted on Secure Supplies company channels without per-message approval, **only** using the fixed templates defined in this repository and in the creator-network auto-responder. This is a standing Class 2 approval under [collab.md](collab.md).

## What is pre-approved

Only the GitHub workflows in this repository become active when this PR is merged. The Telegram and Discord rows below document approved templates only; those automations are not active until the relevant bot is connected, the creator-network code is deployed to a production site, and end-to-end tests pass.
| Channel | Trigger | Template source |
|---|---|---|
| GitHub (this repo) | New join-request issue | `agent-join-ack.yml` posts the one receipt; `autoreply.js` adds `registered` + team label only |
| GitHub (this repo) | Comment on Issue #1 | `.github/scripts/autoreply.js` → `welcomeComment` |
| GitHub (this repo) | Any join post that looks like it contains a secret | `secretWarning` (+ `needs-moderator` label) |
| GitHub (this repo) | Weekly | Team roster issue (counts only) |
| Telegram bot (planned; not active until connected and deployed) | New member; `/start` `/help` `/join` `/missions` `/earn` `/links` `/rules` `/teams`; FAQ keywords | creator-network `netlify/lib/autoreply/templates.ts` |
| Discord bot (planned; not active until connected and deployed) | Slash commands `/join` `/missions` `/earn` `/links` `/rules` `/teams` | same templates |

## What is NOT pre-approved (still needs Daniel, every time)
- Any free-written or AI-generated reply on a company account.
- Any post or comment on someone else's group, page or channel (no auto-joining, no auto-commenting elsewhere).
- Any price, discount, commission change, commitment, money movement, or access change.
- Direct messages to anyone.

## Safety limits built into every auto-responder
- Never replies to bots (prevents bot loops); at most one keyword reply per chat per 60 seconds.
- Links only to our own repos and the README approved-links list.
- Messages that look like they contain secrets get a warning, never an echo of the secret.
- Every template ends with a marker saying it is an automated reply.

Changing any template = a pull request merged by the owner.
