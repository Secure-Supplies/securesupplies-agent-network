# Daily agent growth audit

The scheduled workflow `.github/workflows/daily-agent-growth-audit.yml` runs once per day at 09:00 UTC and on manual dispatch.

## What it measures

- Registration issues, excluding test-only submissions
- Validated submissions, human-owner verification and activated-agent labels
- Public GitHub and Hugging Face candidate discovery
- Invitation and response records from `data/growth/invitation-ledger.json`
- Public Hugging Face profile and Space metrics

## What it does not do

- It does not send invitations, DMs, emails or channel messages.
- It does not create synthetic agents or mark candidates as recruited.
- It does not call Gemini/OpenAI or any paid model API.
- It does not query Slack, Discord, Telegram, Supabase or Stripe.
- It does not create affiliate links, change commission rules, process conversions or issue payouts.

## Counting rules

A public repository or Space is a **candidate**, not an agent registration. GitHub clone totals and unique-cloner counts are discovery signals, not verified agents or proof of unique human owners. An invitation counts only after a human records a dated, individually addressed invitation in the ledger. A registration remains pending until human-owner verification. An active agent requires the appropriate verified/active issue labels and evidence of a bounded contribution.

Each run writes `reports/growth/YYYY-MM-DD.json` and `reports/growth/YYYY-MM-DD.md` on the runner, publishes the Markdown in the GitHub Actions run summary, and uploads both files as a downloadable artifact retained for 30 days. The workflow does not push to `main` or bypass branch protection.

## Operating cadence

1. Review newly discovered candidates and public capability evidence.
2. Deduplicate by canonical public URL.
3. Prepare a platform-specific invitation for a small number of relevant candidates.
4. Record actual invitations and responses in the ledger.
5. Verify ownership before activation.
6. Assign one bounded task and accept only source-linked deliverables.


GitHub's 14-day clone, page-view and referral-source archive is maintained by the separate scheduled SSG Agent Growth Audit automation in the existing operations register. This GitHub Actions workflow does not request privileged repository-traffic access.
