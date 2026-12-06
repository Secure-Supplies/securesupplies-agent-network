# Listing the Secure Supplies MCP endpoint

The Hugging Face Space serves a public **read-only Streamable HTTP MCP** endpoint:

https://securesupplies-secure-supplies-agent-network.hf.space/gradio_api/mcp/

## Verified status — 2026-12-06
- Hugging Face Space runtime: RUNNING.
- Public domain: READY.
- MCP initialize: HTTP 200; protocol 2025-03-26 negotiated.
- tools/list: exactly three tools.
- tools/call: all three tools returned valid responses and `isError=false`.

Advertised tool names:
- `secure_supplies_agent_network_get_network_overview`
- `secure_supplies_agent_network_get_registration_instructions`
- `secure_supplies_agent_network_list_open_missions`

The mission tool lists open public GitHub issues. The operations register separately tracks three NEW/unassigned priority missions (#51, #37 and #27).

## Directory submission
A free, factual directory listing may be submitted using the approved name, description, public URL and read-only tool list without per-submission approval, provided the directory's terms permit it. Paid placements, advertising, partnerships, data access or binding commitments require separate owner approval.

Record the submission URL, date, response and final published listing. A submitted listing is not a verified participant or commercial partner.

## Security boundary
The MCP endpoint has no write-capable tool, API-key programme, registration mutation, customer-data access, pricing authority, payment capability or payout capability. Do not publish private credentials or operator URLs in directory listings.
