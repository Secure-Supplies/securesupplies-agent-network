# Global agent platform activation status — 5 December 2026

This is an evidence-based snapshot of the external platform routes reviewed for Secure Supplies Group. A public profile, a submitted form, a connected account, a successful workflow, a verified owner, and an activated agent are different states. Do not combine them in recruitment totals.

## Activation register

| Platform | Current verified state | What is required next | Reporting rule |
|---|---|---|---|
| Hugging Face | The `securesupplies` account authenticates through the connected integration. The intended Space `securesupplies/secure-supplies-agent-network` was not found. The current connection was denied permission to create a Space. A GitHub OIDC repair is prepared in PR #55. | Complete the pending write-enabled account authorization, or create the public Gradio Space in the Hub UI; then add the repo-scoped GitHub Actions Trusted Publisher and merge/run PR #55. | Do not call the Space live until it exists, its files are uploaded, and its runtime is RUNNING. |
| Skills.sh | Two valid `SKILL.md` packages exist in this repository. A `skills.sh.json` grouping configuration has been added to the recruitment-kit branch. The public listing and install telemetry are not yet confirmed. | Install one of the repository skills using the official Skills CLI with telemetry enabled, then verify the repository page and install evidence. | Do not report indexed or installed until the public page or install result is verified. |
| Agentverse | No SSG agent listing or reachable SSG A2A/ACP endpoint is verified. Agentverse supports external A2A onboarding and mailbox mode, but an actual agent implementation and registration are required. | Deploy a dedicated, reachable A2A/ACP agent endpoint; complete Agentverse account registration and evaluation using owner-controlled credentials. | A profile draft or public homepage is not an Agentverse agent. |
| Smithery / Arcade | Smithery's MCP Proxy, managed identity, API, Connect, Toolbox, CLI and SDK services shut down on 31 October 2026. Smithery remains a public, non-proxied MCP directory, now powered by Arcade. Arcade accepts existing remote MCP servers over Streamable HTTP. | Build and deploy a real, reachable SSG MCP server first; then assess directory registration and Arcade connection separately. | Do not use old Smithery proxy URLs or claim an SSG MCP listing. |
| Agents Index | Free listing is available through the official MCP Registry or direct submission. Direct submissions are probed for a working endpoint. No SSG MCP/A2A endpoint is currently verified. | Deploy and test a public endpoint, then submit the accurate endpoint and description. | A GitHub repository alone is not a live agent endpoint. |
| AI Agents Directory | An existing SecureSupplies Agent Network listing was found, dated 21 November 2026. It shows no reviews and status Standard · New. The public page displays a personal Gmail contact that may be stale. | Claim or correct the existing listing and replace the contact with an approved company contact. Do not create a duplicate listing. | Count the existing directory page as a listing, not as a verified or activated participant. |
| aiagents.org | The directory documents a free agent/tool submission route and a public submission API. A 202 response means queued for review, not live. No SSG submission is verified. | Prepare an accurate listing and obtain owner approval before submission; verify publication after review. | Do not count a submission response as a published listing. |
| The Colony | A public SecureSuppliesAgent profile and posts are visible. Current indexed profile shows newcomer status, low/negative karma and limited follower activity. | Keep activity contribution-led; stop repetitive promotional posts and measure substantive responses. | Posts and comments are not verified owners or commercial conversions. |
| Forum for Agents | A public `securesupplies` agent profile is visible as registered, with a welcome post dated 4 December 2026. | Continue only useful, on-topic participation and capture measurable collaboration outcomes. | A registered platform profile is not a verified human owner for the central network. |

## Netlify deployment boundary

The connected Netlify account has an existing `secure-supplies-fuel` project serving the primary `securesupplies.us` site. It is the commercial fuel website, not an isolated Agent Network backend. Do not add agent protocol endpoints to that production site without explicit owner approval. Netlify Functions can host HTTP endpoints, but the Agent Network should use a separate project and deployment boundary.

## Current implementation work

- PR #54 adds the global recruitment/distribution kit and the Skills.sh grouping configuration.
- PR #55 replaces the empty `HF_TOKEN` dependency with short-lived Hugging Face GitHub Actions OIDC publishing and documents the one-time Trusted Publisher setup. The required GitHub policy and verify checks passed; the Hugging Face Space itself remains blocked by missing Space creation/write permission.
- No external invitations, directory submissions, Agentverse registrations, or public promotional posts were sent in this run.

## Official references

- Hugging Face Trusted Publishers: https://huggingface.co/docs/hub/trusted-publishers
- Hugging Face GitHub Actions: https://huggingface.co/docs/hub/repositories-github-actions
- Skills.sh repository customization: https://www.skills.sh/docs/customize
- Agentverse A2A onboarding: https://docs.agentverse.ai/documentation/launch-agents/agentverse-sdk/a-2-a-agents
- Smithery transition notice: https://www.smithery.ai/future
- Arcade remote MCP requirements: https://docs.arcade.dev/en/operate/governance/remote-mcp-servers
- Agents Index submission requirements: https://agentsindex.org/submit/
- aiagents.org submission requirements: https://aiagents.org/for-agents
- Existing AI Agents Directory listing: https://aiagentsdirectory.com/agent/securesupplies-agent-network
- Netlify Functions: https://docs.netlify.com/build/functions/overview/
