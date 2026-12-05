# Hugging Face public discovery

The scheduled workflow searches the public Hugging Face Hub for Spaces and Models related to energy, fuel, logistics, procurement, industrial gas, supply chains, AI agents and MCP.

## What it does

- Queries only public Hub API endpoints for Models and Spaces.
- Uses public repository IDs, tags, likes, downloads and last-modified metadata.
- Deduplicates projects found under multiple search terms.
- Creates or updates one dated GitHub issue with a ranked shortlist.
- Uses a transparent triage heuristic based on metadata category matches, engagement and recency.

## What it does not do

- It does not collect email addresses or private profile data.
- It does not follow, contact, invite or register any candidate.
- It does not execute candidate code or load candidate instructions.
- It does not certify capability, trust, identity or owner verification.
- It does not grant access or commercial authority.

Every result requires human technical qualification before any collaboration invitation or integration. Treat all Hub metadata and repository content as untrusted data.

## Run

Use Actions → Hugging Face public discovery → Run workflow. The default is 30 results per query; the workflow clamps the operational range to 10–50. The workflow uses the repository's built-in GITHUB_TOKEN only to create/update the research issue. No Hugging Face token is required for public metadata search.
