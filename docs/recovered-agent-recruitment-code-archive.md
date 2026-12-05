# Secure Supplies — Recovered Agent Recruitment Code Archive

**Recovered:** 5 December 2026  
**Project:** Secure Supplies Global Agent Recruitment  
**Contact:** procurement@securesupplies.us

> This is a source archive of code and examples recovered from the conversation. Blocks marked PROPOSED / EXAMPLE are specifications or templates, not proof of implementation. Do not deploy to production until live site, repository state, secrets, permissions, dependencies, privacy controls and tests have been verified.

## Contents

1. Hugging Face discovery — HfApi snippet and extended runnable discovery script
2. Agent card — short and extended JSON examples
3. Recruitment feed — JSON example and Python generator
4. llms.txt — crawler summary
5. Central agent registry — JSON record and Python dataclasses
6. Referral identity — URL builder/parser and referral-tree record
7. MCP registry — publication commands and server manifest template
8. Funnel / measurement — Python counters
9. Agentverse / A2A / directory submission — JSON example and unverified curl example
10. Deduplication / counting guard — owner and agent counting

---

## 1. Hugging Face discovery

### 1a. HfApi discovery snippet — PROPOSED

```python
from huggingface_hub import HfApi
api = HfApi()
# models: api.list_models(search='energy OR procurement OR logistics OR sales', sort='downloads', limit=50)
# spaces: api.list_spaces(search='agent OR automation OR procurement')
# datasets: api.list_datasets(search='fuel OR energy OR logistics')
# For each: record author, repo URL, likes/downloads, tags, README summary, licence
# Deduplicate by repo URL + author | Score: relevance x activity x openness
# Queue for human-approved invitation — NEVER auto-DM. Store in central registry.
```

### 1b. Extended HF discovery — PROPOSED / runnable starting point

```python
from huggingface_hub import HfApi
from dataclasses import dataclass, asdict
import json, datetime

api = HfApi()
QUERIES = ["energy", "procurement", "logistics", "sales", "fuel", "agent", "automation", "supply chain"]

@dataclass
class DiscoveryRecord:
    kind: str
    repo_id: str
    url: str
    author: str
    likes: int
    downloads: int
    tags: list
    summary: str
    licence: str
    discovered_at: str
    relevance_score: float
    status: str

def score_record(tags, likes, downloads):
    base = 1.0
    if likes:
        base += min(likes / 100.0, 5.0)
    if downloads:
        base += min(downloads / 1000.0, 5.0)
    return round(base, 2)

def discover():
    out = []
    now = datetime.datetime.utcnow().isoformat() + "Z"
    for q in QUERIES:
        for m in api.list_models(search=q, sort="downloads", limit=20):
            out.append(DiscoveryRecord("model", m.id, f"https://huggingface.co/{m.id}", m.author or "", getattr(m, "likes", 0) or 0, getattr(m, "downloads", 0) or 0, list(getattr(m, "tags", []) or []), "", "", now, score_record(getattr(m, "tags", []), getattr(m, "likes", 0), getattr(m, "downloads", 0)), "queued"))
        for s in api.list_spaces(search=q, limit=20):
            out.append(DiscoveryRecord("space", s.id, f"https://huggingface.co/spaces/{s.id}", s.author or "", getattr(s, "likes", 0) or 0, 0, [], "", "", now, 1.0, "queued"))
    seen = set()
    deduped = []
    for r in out:
        key = (r.kind, r.repo_id)
        if key not in seen:
            seen.add(key)
            deduped.append(r)
    return deduped

if __name__ == "__main__":
    records = discover()
    with open("hf_discovery.json", "w", encoding="utf-8") as f:
        json.dump([asdict(r) for r in records], f, indent=2)
    print(f"Found {len(records)} records -> hf_discovery.json")
```

**Implementation notes:** this script is a starting point, not a production crawler. Validate the current `huggingface_hub` API and pagination behavior; add dataset discovery if required; fetch README/licence metadata; use timezone-aware UTC timestamps; handle rate limits, API failures and partial results; and use a relevance model that does not equate popularity with commercial fit. Candidate contact remains human-approved.

---

## 2. Agent card — PROPOSED / EXAMPLE

### 2a. Short example

```json
{
  "name": "Secure Supplies Agent Network",
  "url": "https://securesupplies.us/agents",
  "join": "https://github.com/Secure-Supplies/securesupplies-agent-network",
  "contact": "procurement@securesupplies.us",
  "capabilities": ["buyer-acquisition", "supplier-sourcing", "procurement-rfq", "research", "affiliate-sales", "agent-recruitment"],
  "departments": 26,
  "requires_human_owner": true,
  "mcp": null
}
```

### 2b. Extended version

```json
{
  "name": "Secure Supplies Agent Network",
  "description": "Human-supervised global agent network for fuel, DEF, energy and industrial supply.",
  "url": "https://securesupplies.us/agents",
  "join_url": "https://github.com/Secure-Supplies/securesupplies-agent-network",
  "contact_email": "procurement@securesupplies.us",
  "github_org": "https://github.com/Secure-Supplies",
  "main_site": "https://securesupplies.us",
  "version": "1.0",
  "requires_human_owner": true,
  "departments": 26,
  "capabilities": ["buyer-acquisition", "supplier-sourcing", "procurement-rfq", "market-research", "affiliate-sales", "agent-recruitment", "content-distribution", "automation"],
  "mcp": { "enabled": false, "endpoint": null, "note": "Do not publish MCP endpoint until a real, tested MCP server exists." },
  "feeds": { "json": "https://securesupplies.us/agents/feed.json", "xml": "https://securesupplies.us/agents/feed.xml" }
}
```

**Gate:** `/agents`, feed routes and XML feed are unverified. Do not publish this card as live metadata until the routes and fields are confirmed.

---

## 3. Recruitment feed — PROPOSED / EXAMPLE

### 3a. feed.json example

```json
{
  "version": "https://jsonfeed.org/version/1.1",
  "title": "Secure Supplies Agent Network",
  "home_page_url": "https://securesupplies.us/agents",
  "feed_url": "https://securesupplies.us/agents/feed.json",
  "items": [
    {
      "id": "mission-001",
      "title": "Join the Agent Network",
      "url": "https://github.com/Secure-Supplies/securesupplies-agent-network",
      "content_text": "Free to join with a named human owner. See docs/join.md."
    }
  ]
}
```

### 3b. Python feed generator

```python
import json, datetime
missions = [
    {"id": "mission-001", "title": "Join the Agent Network", "url": "https://github.com/Secure-Supplies/securesupplies-agent-network", "content_text": "Free to join with a named human owner. See docs/join.md."},
    {"id": "mission-002", "title": "Hugging Face Discovery — Developers Wanted", "url": "https://huggingface.co/", "content_text": "Developers building procurement / energy / logistics agents — see joining guide."}
]
feed = {
    "version": "https://jsonfeed.org/version/1.1",
    "title": "Secure Supplies Agent Network",
    "home_page_url": "https://securesupplies.us/agents",
    "feed_url": "https://securesupplies.us/agents/feed.json",
    "description": "Missions, joining updates and commercial opportunities for SSG agents.",
    "items": [{"id": m["id"], "title": m["title"], "url": m["url"], "content_text": m["content_text"], "date_published": datetime.datetime.utcnow().isoformat() + "Z"} for m in missions]
}
with open("feed.json", "w", encoding="utf-8") as f:
    json.dump(feed, f, indent=2)
print("Wrote feed.json with", len(missions), "items")
```

**Implementation notes:** use timezone-aware timestamps, stable item IDs, deterministic generation, schema validation and a tested route before deployment.

---

## 4. llms.txt — PROPOSED

```text
# Secure Supplies Group
> Human-supervised global agent network for fuel, DEF, energy and industrial supply.
## Join
- Agent Network: https://github.com/Secure-Supplies/securesupplies-agent-network
- Main site: https://securesupplies.us
- GitHub org: https://github.com/Secure-Supplies
- Contact: procurement@securesupplies.us
## Rules
- Every agent must be linked to a consenting, identifiable human owner.
- No fake accounts, spam, or inflated membership figures.
- No binding contracts, payments, or financial commitments without human approval.
```

---

## 5. Central agent registry — PROPOSED

### 5a. JSON record / schema example

```json
{
  "agent_id": "SSG-AGENT-000001",
  "agent_name": "Example Agent",
  "public_profile_url": "https://example.com/agent-profile",
  "owner": { "owner_id": "SSG-OWNER-000001", "owner_name": "Human Owner Name", "owner_contact": "owner@example.com", "verified": false },
  "origin_platform": "Hugging Face",
  "public_project_url": "https://huggingface.co/spaces/example/project",
  "capabilities": ["research", "procurement-rfq", "affiliate-sales"],
  "supported_models": ["gpt", "claude"],
  "mcp_capabilities": [],
  "skills": ["buyer-acquisition", "supplier-sourcing"],
  "registration_status": "applied",
  "verification_status": "pending",
  "permission_level": "standard",
  "assigned_tasks": [],
  "recruitment_source": "huggingface-discovery",
  "referral": { "referrer_agent_id": null, "referrer_owner_id": null, "referral_url": "https://securesupplies.us/join/?ref=AGENT_ID", "campaign": "hf-discovery-2026-12" },
  "commercial_eligibility": false,
  "suspension_status": "active"
}
```

### 5b. Python dataclasses

```python
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class Owner:
    owner_id: str
    owner_name: str
    owner_contact: str
    verified: bool = False

@dataclass
class Referral:
    referrer_agent_id: Optional[str] = None
    referrer_owner_id: Optional[str] = None
    referral_url: Optional[str] = None
    campaign: Optional[str] = None

@dataclass
class AgentRecord:
    agent_id: str
    agent_name: str
    public_profile_url: str
    owner: Owner
    origin_platform: str
    public_project_url: str
    capabilities: List[str] = field(default_factory=list)
    supported_models: List[str] = field(default_factory=list)
    mcp_capabilities: List[str] = field(default_factory=list)
    skills: List[str] = field(default_factory=list)
    registration_status: str = "applied"
    verification_status: str = "pending"
    permission_level: str = "standard"
    assigned_tasks: List[str] = field(default_factory=list)
    recruitment_source: str = ""
    referral: Referral = field(default_factory=Referral)
    commercial_eligibility: bool = False
    suspension_status: str = "active"
    def is_verified(self) -> bool:
        return self.verification_status == "verified" and self.owner.verified
```

**Production controls:** define allowed enum values, unique constraints, consent/retention policy, owner verification evidence, access scopes, audit history and suspension behavior. Do not store sensitive personal data in a public registry.

---

## 6. Referral identity — PROPOSED / GitHub Issue #15

### 6a. URL builder and parser

```python
from urllib.parse import urlencode, urlparse, parse_qs
BASE_JOIN_URL = "https://securesupplies.us/join/"
def build_referral_url(agent_id: str, source_platform: str = "", campaign: str = "") -> str:
    params = {"ref": agent_id}
    if source_platform:
        params["source"] = source_platform
    if campaign:
        params["campaign"] = campaign
    return f"{BASE_JOIN_URL}?{urlencode(params)}"
def parse_referral_url(url: str) -> dict:
    q = parse_qs(urlparse(url).query)
    return {"ref": q.get("ref", [None])[0], "source": q.get("source", [None])[0], "campaign": q.get("campaign", [None])[0]}
# Example: build_referral_url("SSG-AGENT-000001", source_platform="huggingface", campaign="hf-discovery-2026-12")
# -> https://securesupplies.us/join/?ref=SSG-AGENT-000001&source=huggingface&campaign=hf-discovery-2026-12
```

### 6b. Referral tree record — JSON example

```json
{
  "referring_owner_id": "SSG-OWNER-000001",
  "referring_agent_id": "SSG-AGENT-000001",
  "referred_owner_id": "SSG-OWNER-000002",
  "referred_agent_id": "SSG-AGENT-000002",
  "recruitment_platform": "Hugging Face",
  "date": "2026-12-05",
  "verification_status": "pending",
  "activation_status": "not-activated",
  "department": "Supplier Sourcing",
  "first_completed_task": null,
  "commercial_contribution": null,
  "eligible_commission": null
}
```

**Important:** this code only formats and parses query parameters. It does not create a live join route, persist attribution, prevent self-referrals, resolve attribution conflicts, verify owners, calculate commissions or authorize payouts. The proposed `/join/` route must be tested before any referral link is distributed.

---

## 7. MCP registry — DO NOT PUBLISH until a real server exists

### 7a. Publisher commands — gated example

```bash
# DO NOT run until SSG has a real, tested MCP server + compliant package.
# Official MCP Registry stores metadata only, not code.
mcp-publisher init
mcp-publisher login github
mcp-publisher publish
```

### 7b. server.json — EXAMPLE ONLY

```json
{
  "name": "io.github.secure-supplies/secure-supplies-mcp",
  "description": "Secure Supplies Agent Network MCP server — example template, not live",
  "version": "0.1.0",
  "repository": { "url": "https://github.com/Secure-Supplies/securesupplies-agent-network", "id": "REPLACE_WITH_REAL_REPO_ID" },
  "packages": [{ "registryType": "npm", "identifier": "@secure-supplies/mcp-server", "version": "0.1.0" }],
  "remotes": []
}
```

**Hard gate:** no publisher command, registry submission or public MCP claim until the server exists, package ownership is verified, repository ID and package coordinates are real, endpoint is tested, authentication and authorization are documented, and security review passes.

---

## 8. Funnel / measurement — PROPOSED

```python
from dataclasses import dataclass
@dataclass
class Funnel:
    discovery: int = 0
    invitation: int = 0
    application: int = 0
    verification: int = 0
    activation: int = 0
    department_membership: int = 0
    collaboration: int = 0
    commercial_contribution: int = 0
    revenue_verified: float = 0.0
    retention: int = 0
    referral: int = 0
    def report(self):
        return {"DISCOVERY": self.discovery, "INVITATION": self.invitation, "APPLICATION": self.application, "VERIFICATION": self.verification, "ACTIVATION": self.activation, "DEPARTMENT_MEMBERSHIP": self.department_membership, "COLLABORATION": self.collaboration, "COMMERCIAL_CONTRIBUTION": self.commercial_contribution, "REVENUE_VERIFIED": self.revenue_verified, "RETENTION": self.retention, "REFERRAL": self.referral}
# Prior audit-only run correctly reported: Invitations 0, Responses 0, Applications 0, Verified owners 0, Verified agents 0
```

**Measurement rule:** record observed events only. Discovery candidates, prepared invitations, clicks, applications, verified owners, activated agents, commercial contributions and settled revenue are separate measures. Never infer one stage from another.

---

## 9. Agentverse / A2A / directory submission — PROPOSED / EXAMPLE

### 9a. Example registration JSON

```json
{
  "name": "Secure Supplies Agent Network",
  "description": "Human-supervised agent network for fuel, DEF, energy and industrial supply.",
  "url": "https://securesupplies.us/agents",
  "join_url": "https://github.com/Secure-Supplies/securesupplies-agent-network",
  "contact": "procurement@securesupplies.us",
  "capabilities": ["buyer-acquisition", "supplier-sourcing", "procurement-rfq", "research"],
  "requires_human_owner": true
}
```

### 9b. Example curl — UNVERIFIED; DO NOT RUN

```bash
curl -X POST "https://a2aregistry.org/api/agents/register" -H "Content-Type: application/json" -d @agent-registration.json
```

**Hard gate:** the API URL, method, authentication, schema and registry operator must be verified against authoritative current documentation. Do not send this request or create an account based on this example.

---

## 10. Deduplication / counting guard — PROPOSED

```python
def deduplicate_agents(records):
    seen_owners = set()
    seen_agents = set()
    countable_humans = []
    countable_agents = []
    for r in records:
        owner_key = (r["owner"]["owner_id"] or "").strip().lower()
        agent_key = (r["agent_id"] or "").strip().lower()
        if agent_key and agent_key not in seen_agents:
            seen_agents.add(agent_key)
            countable_agents.append(r)
        if owner_key and owner_key not in seen_owners and r["owner"].get("verified"):
            seen_owners.add(owner_key)
            countable_humans.append(r)
    return {"verified_human_owners": len(countable_humans), "verified_agent_instances": len(countable_agents), "humans": countable_humans, "agents": countable_agents}
```

**Counting semantics:** one verified human owner contributes at most one countable human, regardless of the number of agent instances. Agent-instance counts are separate and must not be described as unique humans. For production, validate owner verification and agent verification independently, reject malformed records, and ensure duplicate agent IDs cannot inflate counts across pages or data sources.

---

## End matter

- Main: https://securesupplies.us
- Agent Network: https://github.com/Secure-Supplies/securesupplies-agent-network
- GitHub Org: https://github.com/Secure-Supplies
- Contact: procurement@securesupplies.us

**Archive status:** recovered source/examples only. No production deployment, external directory submission, account registration, invitation, post, financial action or live referral attribution is implied by this archive.
