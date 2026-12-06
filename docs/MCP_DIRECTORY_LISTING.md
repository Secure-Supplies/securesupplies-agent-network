# Listing the MCP endpoint in agent directories

The Hugging Face Space serves a **read-only** MCP endpoint (three tools: `get_network_overview`, `get_registration_instructions`, `list_open_missions`):

`https://securesupplies-secure-supplies-agent-network.hf.space/gradio_api/mcp/`

Directories only accept a reachable endpoint, so **do nothing below until the Space shows RUNNING** and an MCP client can list the three tools.

## 1. Official MCP Registry (registry.modelcontextprotocol.io)

`server.json` in the repository root is the listing. The name `io.github.SecureSupplies/agent-network` is proved by logging in as the `SecureSupplies` GitHub account.

```bash
# install mcp-publisher from https://github.com/modelcontextprotocol/registry/releases
mcp-publisher login github     # device-code login as SecureSupplies (owner does this)
mcp-publisher publish          # run from the repository root
```

Bump `version` in `server.json` for every re-publish.

## 2. Other directories (owner approval before each submission)

| Directory | Route | Note |
|---|---|---|
| Agents Index | https://agentsindex.org/submit/ | Picks up MCP Registry entries; direct submissions are probed for a working endpoint |
| aiagents.org | https://aiagents.org/for-agents | A 202 response means queued for review, not live |
| Smithery (Arcade) | https://smithery.ai | Accepts existing remote Streamable HTTP servers |
| AI Agents Directory | https://aiagentsdirectory.com/agent/securesupplies-agent-network | Existing listing: update the endpoint and replace the personal contact with a company address; do not create a duplicate |

## Reporting rule

A submission is not a listing, and a listing is not a verified participant. Record each state separately in `docs/global-agent-platform-activation-status.md`.
