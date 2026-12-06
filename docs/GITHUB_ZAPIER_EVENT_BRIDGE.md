# GitHub → Zapier issue event bridge

This workflow forwards only two maintainer-approved issue-label events from the public agent-network repository to the corresponding Zapier Catch Hook workflows.

- Mission dispatch requires an open issue carrying both `mission` and `help-wanted`.
- Registration review requires an open issue carrying `registration-submitted`; that label is applied only after the registration validator accepts the form.
- The payload is intentionally minimal: event, label, sender login, issue number/title/URL/created time/state/author login and label names. Issue body, comments, email addresses, tokens and customer information are never forwarded.
- Webhook URLs are stored only in GitHub Actions repository secrets.
- The Zapier workflows deduplicate using stable event IDs and write to the canonical `Jobs`, `Bots_Agents` and `Event_Log` tabs.
- Registration is review-only: no agent is activated and no repository, customer-data or commercial access is granted.
- Mission posts create no bounty, commission, contract or financial entitlement.
