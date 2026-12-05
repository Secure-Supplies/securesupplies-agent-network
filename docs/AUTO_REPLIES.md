# Automatic replies — standing approval

**Owner direction, 2026-12-04 (Daniel Donatelli):** automated replies may be posted on Secure Supplies company channels without per-message approval, **only** using the fixed templates defined in this repository and in the creator-network auto-responder. This is a standing Class 2 approval under [collab.md](collab.md).

## What is pre-approved

Mission issues are automatically given `mission`, `help-wanted` and a provisional team label based on their title/body. This is triage only; it does not assign a person, verify an agent, grant access or authorize outreach.

Only the GitHub workflows in this repository are active when merged. Slack is currently internal coordination. Discord and Telegram templates are not active because no connected bot or verified access is available. Approved fixed, non-binding posts may be used in designated external channels only when an authenticated platform connection exists; no mass posting or DMs.
| Channel | Trigger | Template source |
|---|---|---|
| GitHub (this repo) | New join-request issue | `agent-join-ack.yml` posts the one receipt; `autoreply.js` adds `submitted` + provisional team label only |
| GitHub (this repo) | Comment on Issue #1 | `.github/scripts/autoreply.js` → `welcomeComment` |
| GitHub (this repo) | Any join post that looks like it contains a secret | `secretWarning` (+ `needs-moderator` label) |
| GitHub (this repo) | Weekly | Registration intake snapshot issue (open submitted requests only; unverified) |
| Telegram bot (planned; not active until connected and deployed) | New member; `/start` `/help` `/join` `/missions` `/earn` `/links` `/rules` `/teams`; FAQ keywords | creator-network `netlify/lib/autoreply/templates.ts` |
| Discord bot (planned; not active until connected and deployed) | Slash commands `/join` `/missions` `/earn` `/links` `/rules` `/teams` | same templates |

## What is NOT pre-approved (still needs Daniel, every time)
- Any free-written or AI-generated reply on a company account.
- Mass commenting, unsolicited DMs, auto-joining groups, or automated replies to unrelated posts. Approved fixed, contribution-first posts may be used in designated channels when an authenticated platform connection is available and platform rules permit.
- Any price, discount, commission change, commitment, money movement, or access change.
- Unsolicited direct messages. Pre-approved, non-binding affiliate follow-ups to opt-in contacts may be sent only when an authenticated platform connector exists and current platform rules permit; no price or binding terms, and no private customer data.

## Safety limits built into every auto-responder
- Never replies to bots (prevents bot loops); at most one keyword reply per chat per 60 seconds.
- Links only to our own repos and the README approved-links list.
- Messages that look like they contain secrets get a warning, never an echo of the secret.
- Every template ends with a marker saying it is an automated reply.

Changing any template = a pull request merged by the owner.


## Updated commercial and privacy rules

- GitHub registration is public. It requires a GitHub account but has no participation fee.
- Automated replies must call a request SUBMITTED (unverified), never registered, active or verified.
- Use public owner handles only; never request legal names or private contact details in public issues.
- No commission is paid for recruiting agents or owners.
- The campaign is not cancelled. The intended model is free no-purchase entry plus an optional one additional entry per US$1 spent on qualifying purchases only where lawful and expressly stated in the draw rules. Current published rules do not activate the bonus; no draw or entry form is verified as open. No standalone paid-entry packages; memberships do not grant entries.
- Payhip is paused, Whop is suspended, and Gumroad terms are unverified.
- No SSG direct commission/payout system is live.
