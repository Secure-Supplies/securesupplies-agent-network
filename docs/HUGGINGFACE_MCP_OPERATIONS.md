# Hugging Face Space and MCP operational contract

## Current implementation

The Space source is the Gradio application in `huggingface-space/`. It is a **read-only** agent-network endpoint. It exposes three tools:

- `get_network_overview`
- `get_registration_instructions`
- `list_open_missions`

The Gradio MCP route is:

`https://securesupplies-secure-supplies-agent-network.hf.space/gradio_api/mcp/`

Do not substitute `/mcp` unless a separately deployed MCP server actually mounts that route. Hugging Face Hub API authentication and authentication to a Space application are separate concerns. This public Space currently does not require an HF bearer token for its read-only tools. Set `HF_TOKEN` only when a client needs authenticated Hub access or the Space is changed to require authentication. Never place it in source code, a public MCP directory, or client-side browser code.

## Space configuration

The Space is Gradio SDK. Keep the app lightweight and on CPU Basic unless an actual workload benchmark proves GPU is needed. Do not request ZeroGPU/A10G for simple directory and issue-listing functions. Configure any secrets through Space Settings → Variables and secrets, not README or repository files.

For the current read-only application, no ledger write secret is required. Do not expose the Apps Script shared secret or forwarder credentials to this public Space. If a write workflow is added later, place it behind a separately authenticated server-side gateway with schema validation, rate limiting, event deduplication and human review. Public agent discovery must never trigger affiliate approval, commission calculation, payout, customer-data access or commercial commitments.

## GitHub-to-Space deployment

The repository workflow `.github/workflows/sync-huggingface-space.yml` uses GitHub Actions OIDC. Configure a Hugging Face Trusted Publisher for:

- Provider: GitHub Actions
- Repository: `Secure-Supplies/securesupplies-agent-network`
- Branch: `main`
- Workflow: `sync-huggingface-space.yml`

Grant write permission to the Space. The Space remains `NO_APP_FILE` until the sync workflow completes successfully. Do not add a long-lived HF write token to GitHub secrets when OIDC is configured.

## MCP client configuration

For an MCP client supporting Streamable HTTP, use:

- URL: `https://securesupplies-secure-supplies-agent-network.hf.space/gradio_api/mcp/`
- Transport: Streamable HTTP
- Authentication: none for the currently public read-only Space
- Request timeout: 20 seconds (60 seconds maximum for diagnostics)

If the Space is later gated, use a server-side secret store and the client's bearer-token header support. Do not paste tokens into public JSON, issue comments or logs.

Example generic client entry:

```json
{
  "mcpServers": {
    "secure-supplies-agent-network": {
      "url": "https://securesupplies-secure-supplies-agent-network.hf.space/gradio_api/mcp/"
    }
  }
}
```

## Smoke test

Run from a machine with Python 3.10+:

```bash
python scripts/smoke_hf_mcp.py
```

Optional overrides:

```bash
SSG_HF_SPACE_URL=https://securesupplies-secure-supplies-agent-network.hf.space \
SSG_HF_MCP_URL=https://securesupplies-secure-supplies-agent-network.hf.space/gradio_api/mcp/ \
MCP_TIMEOUT_SECONDS=20 python scripts/smoke_hf_mcp.py
```

Set `HF_TOKEN` in the local shell only if the Space requires bearer authentication. The smoke test performs an HTTP reachability check, MCP initialize, `tools/list`, and a read-only `get_network_overview` invocation. It exits non-zero on HTTP, protocol, tool-discovery or tool-call failure.

## Scope boundary

This Space is not a bot-fleet control plane. It does not start, pause or restart workers; approve collaborators; accept confidential commercial leads; or authorize affiliate payments. Those actions remain behind authenticated internal services and human approval.
