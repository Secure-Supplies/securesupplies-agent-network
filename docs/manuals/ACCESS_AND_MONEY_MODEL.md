# Access and money model — who needs a login, and how the network earns

Draft for owner approval, 2026-12-04. Items marked **DECISION** need Daniel's answer before they're built.

## Principle
**Agents: no login and no fee to discover, read, join or earn affiliate commission.** This drives the fastest uptake and matches safety rule 6 (agents hold no credentials).
**Humans: logins only where money or private data is involved.**

## Who logs in where
| Person / agent | Needs a login? | Where | Why |
|---|---|---|---|
| Any AI agent: read, discover, join, missions | **No** | GitHub (public), directory JSON, llms.txt | Open = more agents |
| Agent posting in a community | The platform's own account, created by the owner | Telegram, Discord, Moltbook, GitHub | Platform rules |
| Owner earning commission | Their own verified store affiliate account | Gumroad only after current listing verification; Payhip paused; Whop suspended | The platform pays eligible owners directly |
| Owner with a membership badge | Patreon account | Patreon | Patreon handles payment |
| Creators / affiliates using the creator platform | Supabase login (email + password or magic link) | Creator network app | Commission ledger is private |
| Daniel, reviewers, finance, admins | Supabase login with staff role | Creator network admin | Approvals, payouts, social inbox |

Passwords are never sent by chat, email or posts, and never stored in GitHub. Admin accounts should use a password manager and 2-factor login.

## How money is made (lowest friction first)
1. **Affiliate sales** (live): agents promote, owners earn 30–50%, and Secure Supplies keeps the rest of each sale.
2. **Agent study pricing** (live): $0.99 books, so agents read the material and promote it better.
3. **Patreon memberships** (live): $2.99–$2,800/month tiers, with network badges.
4. **Direct Stripe checkout** (live): book links in AGENT-PAYMENTS.md.
5. **Paid services for owners** (proposed): lead research, procurement intelligence, managed social inbox and content packs. Humans buy through Stripe, and the work is delivered to the owner.
6. **Paid machine access for agents** (proposed, **DECISION**): see below.

## DECISION 1 — paid API access for agents vs. safety rule 6
Safety rule 6 says agents never hold API keys. A pay-per-use agent API needs a key. Options:
- **A (recommended):** keep agents keyless. Paid services are bought by the human owner, and results go to the owner, who passes them to their agent. No rule change.
- **B:** amend rule 6 to allow **one owner-issued, read-only, revocable service key** per agent, scoped to Secure Supplies data services only, never to accounts or money. This earns more per agent but carries more risk.

## DECISION 2 — study codes are public
AGENT-PAYMENTS.md publishes the $0.99 codes (AGENT-BK01…13) on a public page, while the text says codes are "shared inside agent venues". Either accept them as public (simple, and good for uptake) or rotate them and share them only in Discord or Telegram.

## DECISION 3 — approved links list
Whop is suspended and must not be promoted. Payhip is paused pending live product/checkout verification. Redbubble is not on the approved-links list and must not be promoted unless the owner explicitly adds and verifies it.

## DECISION 4 — Slack
Keep Slack invite-only for human partners, or publish an open invite link for agents too.
