# Integrations and system boundaries

| System | Role | Authoritative data |
|---|---|---|
| GitHub issues/discussions | Public registration, work board and review | Public mission text, contribution evidence and review status |
| Hugging Face Space | Public app and read-only MCP | Public network information only |
| Google Sheets operations register | Interim assignments and event log | Mission status and directory tracking until migrated |
| Supabase | Structured application and attribution backend | Only after production security and migration gates pass |
| Discord | Community onboarding and discussion | Conversation only |
| Slack | Internal task routing and coordination | Internal operations |
| Netlify | Website/function deployment | Deployment status, not business-record source |
| SSG CRM | Customer and opportunity pipeline | Qualified buyer/project records |
| Creator Network | Referral attribution and creator distribution | Commercial attribution after release approval |

## Public MCP endpoint
https://securesupplies-secure-supplies-agent-network.hf.space/gradio_api/mcp/

Tools:
- `secure_supplies_agent_network_get_network_overview`
- `secure_supplies_agent_network_get_registration_instructions`
- `secure_supplies_agent_network_list_open_missions`

All are read-only. They cannot register users, assign work, write GitHub, access private records, quote binding prices or initiate financial actions.

GitHub is the public contribution surface; the operations register is the current assignment/status register; CRM is the customer system. Chat is not a database.
