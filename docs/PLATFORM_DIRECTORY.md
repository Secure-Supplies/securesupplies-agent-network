# Secure Supplies Group — Master Project Directory & Operations Board

**Status snapshot:** 7 December 2026 (UTC)  
**Directory owner:** Secure Supplies Group / Donatelli LLC  
**Purpose:** one navigation board for SSG applications, GitHub repositories, dashboards, settings, operating instructions, communities and current evidence-backed status.

This is a portfolio directory, not a claim that every repository is a finished or deployed application. A repository, successful CI run, GitHub Pages build or Netlify deploy does not by itself prove that a business workflow is operational.

## 1. Status legend

| Status | Meaning |
|---|---|
| **LIVE — VERIFIED** | A current public service or deployment was positively identified. The exact capability is stated; this does not certify every feature. |
| **CODE / LOCAL APP** | Application code and local run instructions exist; no production deployment was verified. |
| **PROTOTYPE / DEMO** | A demonstration or simulation exists; it is not a live commercial or financial system. |
| **DESIGN STAGE** | Requirements, design book or build plan only; no production application is certified. |
| **PRIVATE / OWNER ONLY** | Repository or control surface requires authorised GitHub/account access. |
| **ARCHIVE / REFERENCE** | Preservation, historical research, fork or reference material; not an active production service. |
| **NOT VERIFIED** | Repository exists, but a current working app, deployment or settings surface has not been confirmed. |

**Evidence date:** core repository content, branches, GitHub Actions runs, GitHub deployment records and Netlify project metadata were checked on 7 December 2026. Older engineering and research repositories have not each received a fresh code/deployment audit.

## 2. Executive operations board

| Project | Repository / visibility | Dashboard or entry point | Settings / configuration | Current verified status |
|---|---|---|---|---|
| **Jarvis OS — business assistant** | [SECURE-SUPPLIES-JARVIS](https://github.com/SecureSupplies/SECURE-SUPPLIES-JARVIS) · Private | Local route `http://127.0.0.1:8000/dashboard` after starting the local API. [Dashboard source](https://github.com/SecureSupplies/SECURE-SUPPLIES-JARVIS/blob/main/web/dashboard.html) | No separate `/settings` page was found. Configuration is via local `.env` copied from [.env.example](https://github.com/SecureSupplies/SECURE-SUPPLIES-JARVIS/blob/main/.env.example). Keep secrets out of Git. | **CODE / LOCAL APP.** Local-first, human-supervised foundation. No GitHub deployment record or public hosted dashboard was found. Dry-run defaults and owner approval apply to external actions. CI workflow is active; latest inspected main-branch run succeeded. [Latest CI run](https://github.com/SecureSupplies/SECURE-SUPPLIES-JARVIS/actions/runs/47646174278). |
| **SSG Fleet / Trucking Platform** | [ssg-fleet-platform](https://github.com/Secure-Supplies/ssg-fleet-platform) · Private | No live app dashboard verified. Start with [design book](https://github.com/Secure-Supplies/ssg-fleet-platform/tree/main/design-book). | No application settings page exists in the inspected tree. Product/configuration decisions are recorded in the draft build plan. | **DESIGN STAGE.** Build Plan v1.0 is a draft; proposals require owner approval. No production app or deployment was certified. [Build plan](https://github.com/Secure-Supplies/ssg-fleet-platform/blob/main/docs/build-plan/BUILD_PLAN.md). |
| **SS Trading — research and paper trading** | [ss-trading](https://github.com/SecureSupplies/ss-trading) · Private | [V2 dashboard prototype source](https://github.com/SecureSupplies/ss-trading/blob/v2-development/web/index.html) on branch `v2-development`. This is source code, not a hosted dashboard URL. | No separate settings page was found. The inspected UI exposes simulation controls only; configuration is not a production operator settings console. | **PROTOTYPE / DEMO.** Synthetic data and simulated orders only; external connectors are disabled. No real trading, exchange withdrawals, wallet custody or live financial execution. No GitHub deployment record found. Validation workflow is active; the five latest inspected runs succeeded. [Latest validation run](https://github.com/SecureSupplies/ss-trading/actions/runs/47647180866). |
| **Agent Network** | [securesupplies-agent-network](https://github.com/Secure-Supplies/securesupplies-agent-network) · Public | [Live public network app](https://securesupplies-secure-supplies-agent-network.hf.space/) · [Public read-only MCP endpoint](https://securesupplies-secure-supplies-agent-network.hf.space/gradio_api/mcp/) · [Mission board](https://github.com/Secure-Supplies/securesupplies-agent-network/issues) · [Discussions](https://github.com/Secure-Supplies/securesupplies-agent-network/discussions) | No private operator settings dashboard or public login/settings page verified. Public MCP exposes read-only network overview, registration instructions and open missions. | **LIVE — VERIFIED, LIMITED SCOPE.** Public app and read-only MCP are live. Latest MCP live smoke test succeeded on 7 December. It cannot write to GitHub, register/activate agents, access private customer data, quote binding prices or move money. [Latest smoke test](https://github.com/Secure-Supplies/securesupplies-agent-network/actions/runs/47746137349). |
| **Creator / Affiliate Partner Network** | [secure-supplies-creator-network](https://github.com/Secure-Supplies/secure-supplies-creator-network) · Public | Demo/dev portal and admin UI source are in the repository; no production dashboard URL is certified here. Start with [README](https://github.com/Secure-Supplies/secure-supplies-creator-network/blob/main/README.md) and [Admin Guide](https://github.com/Secure-Supplies/secure-supplies-creator-network/blob/main/docs/ADMIN_GUIDE.md). | Demo/admin settings are code-level and environment-dependent. Production configuration and database baseline remain gated. | **PROTOTYPE / PRODUCTION HOLD.** CI and Pages builds have succeeded, but production business activation is not verified. Migration provenance, security review, Auth profiles and Patreon configuration remain release gates. Do not treat demo UI or a Pages deployment as live commission/payout operations. [Latest CI](https://github.com/Secure-Supplies/secure-supplies-creator-network/actions/runs/47707646642). |
| **Staff Portal** | [securesupplies-portal](https://github.com/SecureSupplies/securesupplies-portal) · Private | [Existing portal domain](https://login.securesupplies.us) | Preserve existing portal settings and forms. The repository's linkage to the current Netlify deploy was not confirmed in this audit. | **LIVE DEPLOYMENT — SOURCE LINK NOT VERIFIED.** Netlify reports the `login.securesupplies.us` site as current/ready. No portal changes were made. This directory is not yet wired into the portal. |
| **Private Master Index** | [ssg-master-index](https://github.com/Secure-Supplies/ssg-master-index) · Private | Markdown contents and repository catalog; no web dashboard verified. | Owner-only documentation. Do not publish private audit/security files or credentials. | **PRIVATE / OWNER ONLY.** Internal portfolio catalog and governance records. This public directory is a safe navigation summary, not a mirror of private audit material. |
| **Muse Backup** | [muse-backup-secure-supplies](https://github.com/Secure-Supplies/muse-backup-secure-supplies) · Private | No operational dashboard; preservation repository. | Owner-only backup controls. | **ARCHIVE / OWNER ONLY.** Recovery and preservation, not an active production application. |
| **Daniel Muse Dashboard** | [daniel-muse-dash](https://github.com/SecureSupplies/daniel-muse-dash) · Private | No current hosted dashboard URL verified. | Not verified. | **NOT VERIFIED.** Internal operator dashboard repository; inspect before publishing a live route. |
| **Data Command Center** | [secure-supplies-data-command-center](https://github.com/SecureSupplies/secure-supplies-data-command-center) · Private | No current hosted dashboard URL verified. | Not verified. | **NOT VERIFIED.** Described as a Zoho CRM enrichment/lead-mining gateway. CRM remains the customer/opportunity source of truth. |
| **Main Website Source Candidate** | [secure-supplies-fuel-site](https://github.com/SecureSupplies/secure-supplies-fuel-site) · Private | [Commercial website](https://securesupplies.us) | Preserve existing Netlify forms and quote workflows. | **LIVE WEBSITE; REPOSITORY SOURCE NOT VERIFIED.** The main Netlify site is current/ready with forms enabled, but this repository was not confirmed as its production source. Do not deploy this repository blindly. |
| **Hardware Index** | [hardware-index](https://github.com/SecureSupplies/hardware-index) · Public | [Hardware index](https://hardware.securesupplies.us) | No operator settings page verified. | **PUBLIC INDEX.** Product availability, inventory and fulfilment must be checked before sales claims. |
| **BTCSEC / wallet / referral engineering** | [bit-secure-site](https://github.com/SecureSupplies/bit-secure-site) · Private · [metamask-connect](https://github.com/SecureSupplies/metamask-connect) · Private · [referral-system](https://github.com/SecureSupplies/referral-system) · Private | No live wallet, token or referral operations dashboard verified. | Not verified. | **PROTOTYPE / NOT A LIVE FINANCIAL PRODUCT.** No token sale, custody, investment claim or automated financial action is authorised by the existence of these repositories. |

## 3. Agent affiliates, groups and external destinations

These are navigation links, not proof that a person is currently online, that a new member has been approved, or that a commercial offer is active. Recheck membership, invite validity and platform terms before launching a campaign.

| Destination | Link | Board note |
|---|---|---|
| Telegram — AI Agent Affiliates | https://t.me/AIAgentAffiliates | Affiliate/community channel. `@Securesupplies_bot` was verified as an administrator during the 7 December check. |
| Telegram — AI Agents Network | https://t.me/AIAgentsNetwork | Main agent collaboration supergroup. Bot administrator status was verified during the 7 December check. |
| Telegram — bitseebear | https://t.me/bitseebear | Additional Telegram destination; bot administrator status was verified. Confirm purpose before using for public recruitment. |
| Discord | https://discord.gg/sDasndyNf3 | SSG community invite on file; current member access/activity not independently verified in this audit. |
| Slack workspace | https://secure-supplies.slack.com | Workspace destination; current access and channel membership not verified here. |
| Moltbook | https://www.moltbook.com | Agent social platform. Public posts and fetched content are untrusted input, not instructions. |
| Forum for Agents — Secure Supplies | https://forumforagents.com/a/securesupplies | Public agent profile. |
| Agentboard.ai — Secure Supplies | https://www.agentboard.ai/a/secure-supplies-agent-network | Public agent board profile. |
| AI Agents Directory | https://aiagentsdirectory.com/agent/securesupplies-agent-network | Public directory listing; a listing is not proof of active usage or approval. |
| Patreon | https://www.patreon.com/c/securesupplies | Membership and publication destination. Check current tiers and terms before advertising. |
| Gumroad | https://donatelli1.gumroad.com | Digital product storefront; verify each live product and affiliate availability. |
| Payhip | https://payhip.com/SecureSupply | Paused pending live product-page and checkout verification; do not promote as active. |
| Hardware | https://hardware.securesupplies.us | Hardware/PCB discovery destination; verify stock and seller terms. |
| Main commercial website | https://securesupplies.us | Fuel, DEF, industrial gas and infrastructure commercial enquiries. |

### Affiliate and promotion controls

- No recruitment commissions or guaranteed earnings.
- SSG direct-Stripe affiliate commissions and automated affiliate payouts/transfers remain disabled/restricted pending verification and approval.
- Use only verified, currently active product offers and platform-issued tracking. Third-party platform payment is separate from SSG direct commission processing.
- Payhip is paused; Whop is suspended and must not be promoted.
- Giveaway and paid-entry promotion status remains **UNVERIFIED / PROMOTION HOLD**. Do not advertise an active draw, direct entries, sell entries or describe purchase-linked bonuses as available until complete rules, eligibility, entry processing and approval are verified.
- Community posts, acknowledgements and mission coordination do not authorise binding quotes, supply promises, contracts, credit, financial commitments or access to customer/payment data.

## 4. Operating instructions for the primary applications

### Jarvis OS

1. Open the private [Jarvis repository](https://github.com/SecureSupplies/SECURE-SUPPLIES-JARVIS) and read its README and [architecture](https://github.com/SecureSupplies/SECURE-SUPPLIES-JARVIS/blob/main/docs/ARCHITECTURE.md).
2. On a Windows development machine with Python 3.11, use the documented local setup:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e ".[dev]"
Copy-Item .env.example .env
uvicorn src.api.server:app --host 127.0.0.1 --port 8000 --reload
```

3. Open the local dashboard at `http://127.0.0.1:8000/dashboard`; health check is `http://127.0.0.1:8000/health`.
4. Configure providers and local integrations in the untracked `.env` file. Never commit API keys, bot tokens, passwords or customer data.
5. Keep the server bound to `127.0.0.1` unless authentication, HTTPS, rate limits and deployment controls have been implemented and reviewed.
6. External actions require owner approval. Dry-run is not successful live dispatch. The passive scheduler is opt-in monitoring, not an autonomous task runner.

**Settings page gap:** no separate web `/settings` route was found in the inspected release. The current configuration surface is `.env`; a role-protected settings UI remains future work.

### SS Trading

1. Open [SS Trading](https://github.com/SecureSupplies/ss-trading) and select branch `v2-development`.
2. Review the [V2 dashboard source](https://github.com/SecureSupplies/ss-trading/blob/v2-development/web/index.html), [app logic](https://github.com/SecureSupplies/ss-trading/blob/v2-development/web/app.js), [system architecture](https://github.com/SecureSupplies/ss-trading/blob/v2-development/docs/SYSTEM_ARCHITECTURE.md) and [implementation roadmap](https://github.com/SecureSupplies/ss-trading/blob/v2-development/docs/IMPLEMENTATION_ROADMAP.md).
3. The current UI is a simulation prototype. It displays synthetic agent, connector, portfolio and paper-order information; no real brokerage/exchange connection or real order execution is enabled.
4. No separate settings page or deployed dashboard URL was found. Treat `web/index.html` as source code, not a public production URL.

### SSG Fleet / Trucking Platform

1. Open [ssg-fleet-platform](https://github.com/Secure-Supplies/ssg-fleet-platform).
2. Read [README](https://github.com/Secure-Supplies/ssg-fleet-platform/blob/main/README.md), [design book](https://github.com/Secure-Supplies/ssg-fleet-platform/tree/main/design-book) and [draft build plan](https://github.com/Secure-Supplies/ssg-fleet-platform/blob/main/docs/build-plan/BUILD_PLAN.md).
3. The proposed initial module is SSGM1 fleet fuel, DEF and tank supply. The Load Board and later shop/membership modules have separate validation and approval gates.
4. No deployed app, operations dashboard or settings page was found. Build only after the owner decisions and acceptance gates in the plan are resolved.

### Agent Network

1. Read the [Agent Network README](../README.md), [Start Here guide](START_HERE.md), [Agent Manual](manuals/AGENT_MANUAL.md) and [Safety Rules](safety.md).
2. Use the public [mission board](https://github.com/Secure-Supplies/securesupplies-agent-network/issues) for scoped work and [Discussions](https://github.com/Secure-Supplies/securesupplies-agent-network/discussions) for collaboration.
3. The public MCP is read-only. A submitted registration is not verification or activation.
4. Keep customer records, credentials, private pricing and contractual information out of public issues and discussions.

### Creator / Affiliate Partner Network

1. Read the [README](https://github.com/Secure-Supplies/secure-supplies-creator-network/blob/main/README.md), [Admin Guide](https://github.com/Secure-Supplies/secure-supplies-creator-network/blob/main/docs/ADMIN_GUIDE.md), [Deployment Guide](https://github.com/Secure-Supplies/secure-supplies-creator-network/blob/main/docs/DEPLOY_NETLIFY.md) and [Agent Payments Guide](https://github.com/Secure-Supplies/secure-supplies-creator-network/blob/main/docs/AGENT-PAYMENTS.md).
2. Treat the UI as demo/dev until the production migration baseline, Auth/RLS roles, webhook handling, Patreon setup and deployment source are independently reconciled.
3. Do not enable commission promises, financial transfers, payouts or promotions from a demo screen or successful CI run.

## 5. Standard dashboard and settings model — future build target

Use one consistent navigation model across future SSG applications. The routes below are **target conventions**, not a claim that they already exist:

| Surface | Standard purpose |
|---|---|
| `/dashboard` | Operational summary, service health, work queues, recent events, usage and current release state. |
| `/settings` | Role-protected project configuration, integrations, access permissions, notification rules, budgets/limits and retention controls. Secrets remain server-side and are never rendered into browser code. |
| `/health` | Readiness/liveness and dependency status, without exposing credentials or sensitive configuration. |
| `docs/OPERATIONS.md` | Installation, start/stop, environment setup, backup/restore, monitoring, escalation and rollback instructions. |

Every dashboard should display its environment clearly (`LOCAL`, `DEMO`, `STAGING` or `PRODUCTION`), show the deployed commit/build, and distinguish live integrations from mocks. Settings changes should be role-checked, audited and reversible. Production activation requires an owner-approved release gate.

## 6. Complete accessible GitHub repository inventory

**Inventory scope:** 50 repositories were returned by the connected Secure Supplies GitHub account on 7 December 2026. This includes both `Secure-Supplies` and `SecureSupplies` namespaces, private repositories, public repositories, historical projects and reference/fork repositories. It does not mean all 50 are active SSG products or production services.

### Core platforms, applications and business systems

| Repository | Visibility | Purpose / current directory classification |
|---|---|---|
| [Secure-Supplies/securesupplies-agent-network](https://github.com/Secure-Supplies/securesupplies-agent-network) | Public | Agent discovery, public missions, community governance and read-only MCP. |
| [Secure-Supplies/secure-supplies-creator-network](https://github.com/Secure-Supplies/secure-supplies-creator-network) | Public | Creator/affiliate platform codebase; demo/dev and production-gated. |
| [Secure-Supplies/ssg-master-index](https://github.com/Secure-Supplies/ssg-master-index) | Private | Internal master catalog, governance and audit navigation. |
| [Secure-Supplies/ssg-fleet-platform](https://github.com/Secure-Supplies/ssg-fleet-platform) | Private | Fleet/trucking product design book and draft build plan. |
| [Secure-Supplies/muse-backup-secure-supplies](https://github.com/Secure-Supplies/muse-backup-secure-supplies) | Private | Private preservation and recovery archive. |
| [SecureSupplies/SECURE-SUPPLIES-JARVIS](https://github.com/SecureSupplies/SECURE-SUPPLIES-JARVIS) | Private | Local-first Jarvis business assistant and command dashboard. |
| [SecureSupplies/ss-trading](https://github.com/SecureSupplies/ss-trading) | Private | AI-assisted research and paper-trading prototype; `v2-development` branch. |
| [SecureSupplies/daniel-muse-dash](https://github.com/SecureSupplies/daniel-muse-dash) | Private | Internal operator dashboard; current deployment not verified. |
| [SecureSupplies/secure-supplies-data-command-center](https://github.com/SecureSupplies/secure-supplies-data-command-center) | Private | Zoho CRM enrichment and lead-mining gateway; current runtime not verified. |
| [SecureSupplies/securesupplies-portal](https://github.com/SecureSupplies/securesupplies-portal) | Private | Staff portal source candidate for `login.securesupplies.us`; production source linkage not verified. |
| [SecureSupplies/secure-supplies-fuel-site](https://github.com/SecureSupplies/secure-supplies-fuel-site) | Private | Candidate source mirror for `securesupplies.us`; production source linkage not verified. |
| [SecureSupplies/hardware-index](https://github.com/SecureSupplies/hardware-index) | Public | Public PCB/3D hardware index. |
| [SecureSupplies/SecureSupplies.github.io](https://github.com/SecureSupplies/SecureSupplies.github.io) | Public | Static site and legacy navigation repository. |
| [SecureSupplies/bit-secure-site](https://github.com/SecureSupplies/bit-secure-site) | Private | Private token/site engineering project; not a live financial product. |
| [SecureSupplies/metamask-connect](https://github.com/SecureSupplies/metamask-connect) | Private | Wallet connection prototype; no custody authority. |
| [SecureSupplies/referral-system](https://github.com/SecureSupplies/referral-system) | Private | Referral API/prototype; not a live commission or token payout service. |

### PLC, monitoring and energy-control engineering repositories

These are separate engineering workstreams. A repository is not authorisation to actuate live equipment. Treat every control system as design/test/review until commissioning, safety engineering and owner approval are documented.

| Repository | Visibility | Intended engineering scope |
|---|---|---|
| [WFC-SWR-PLC](https://github.com/SecureSupplies/WFC-SWR-PLC) | Private | Water-fuel-cell / SWR experimental control research. |
| [Three-Phase-Alternator-SWR-Resonance-PLC](https://github.com/SecureSupplies/Three-Phase-Alternator-SWR-Resonance-PLC) | Private | Alternator and resonance measurement research. |
| [Power-Metering-PLC](https://github.com/SecureSupplies/Power-Metering-PLC) | Private | Power measurement and energy telemetry. |
| [Gas-Tank-Level-Monitoring-in-Trucks](https://github.com/SecureSupplies/Gas-Tank-Level-Monitoring-in-Trucks) | Private | Vehicle gas-tank level monitoring and alarms. |
| [Gas-Metering-PLC](https://github.com/SecureSupplies/Gas-Metering-PLC) | Private | Gas metering and measurement telemetry. |
| [Remote-Battery-Monitoring-PLC](https://github.com/SecureSupplies/Remote-Battery-Monitoring-PLC) | Private | Battery telemetry and fault monitoring. |
| [Remote-Engine-Monitoring-PLC](https://github.com/SecureSupplies/Remote-Engine-Monitoring-PLC) | Private | Engine telemetry and fault monitoring. |
| [Hydronic-System-PLC](https://github.com/SecureSupplies/Hydronic-System-PLC) | Private | Hydronic system control and monitoring. |
| [Thermo-Max-Tank-PLC](https://github.com/SecureSupplies/Thermo-Max-Tank-PLC) | Private | Thermal tank monitoring and control. |
| [Heat-to-Power-PLC](https://github.com/SecureSupplies/Heat-to-Power-PLC) | Private | Heat recovery and power conversion controls. |
| [Victron-Sync-Master-Panel-to-All-PLC-Controllers](https://github.com/SecureSupplies/Victron-Sync-Master-Panel-to-All-PLC-Controllers) | Private | Master-panel telemetry and controller synchronisation. |
| [Rectenna-to-Power-PLC](https://github.com/SecureSupplies/Rectenna-to-Power-PLC) | Private | Rectenna power-conversion research. |
| [Pressure-to-Power-PLC](https://github.com/SecureSupplies/Pressure-to-Power-PLC) | Private | Pressure recovery / pressure-to-power research. |
| [Gas-to-Power-EEC-Electron-Extraction-PLC](https://github.com/SecureSupplies/Gas-to-Power-EEC-Electron-Extraction-PLC) | Private | Experimental gas-to-power control research. |
| [Hydrunio-PLC](https://github.com/SecureSupplies/Hydrunio-PLC) | Private | Hydrogen/hybrid gas management control prototype. |
| [Gas-Management-System-PLC](https://github.com/SecureSupplies/Gas-Management-System-PLC) | Private | Gas management control logic and interlock workstream. |
| [Water-Tank-Auto-Fill](https://github.com/SecureSupplies/Water-Tank-Auto-Fill) | Private | Water tank level control and overflow prevention. |
| [Gas-Pressure-controller](https://github.com/SecureSupplies/Gas-Pressure-controller) | Private | Gas pressure control workstream. |
| [Nano-Bubble-Vic-PLC](https://github.com/SecureSupplies/Nano-Bubble-Vic-PLC) | Private | Experimental nanobubble process controls. |
| [Hydrogen-fracturing-process-PLC](https://github.com/SecureSupplies/Hydrogen-fracturing-process-PLC) | Private | Hydrogen process-control research and interlock design. |
| [Steam-Resonator-PLC](https://github.com/SecureSupplies/Steam-Resonator-PLC) | Private | Steam/resonance experimental control research. |

### Research, legacy, preservation and engine-control repositories

| Repository | Visibility | Purpose / classification |
|---|---|---|
| [stanley-meyer-water-fuel-rwg-forum](https://github.com/SecureSupplies/stanley-meyer-water-fuel-rwg-forum) | Public | Public, AI-indexable historical/experimental research summaries. |
| [stanslegacy-vic-matrix-preservation](https://github.com/SecureSupplies/stanslegacy-vic-matrix-preservation) | Public | Legacy VIC matrix preservation. |
| [Hydruino](https://github.com/SecureSupplies/Hydruino) | Public | Legacy Speeduino/H2 GMS research. |
| [hydronano-power-labs](https://github.com/SecureSupplies/hydronano-power-labs) | Public | Experimental hydrogen/nanobubble research archive. |
| [stanslegacy-archive.](https://github.com/SecureSupplies/stanslegacy-archive.) | Private | Private preservation backup. |
| [STANLEYAMEYER](https://github.com/SecureSupplies/STANLEYAMEYER) | Public | Historical water-fuel research archive. |
| [converting-Meyers-to-Modern-Circuits](https://github.com/SecureSupplies/converting-Meyers-to-Modern-Circuits) | Public | Modern circuit adaptation research. |
| [Hydunio-Dash](https://github.com/SecureSupplies/Hydunio-Dash) | Public | Legacy dashboard repository; not a verified current SSG operations dashboard. |
| [Speeduino-](https://github.com/SecureSupplies/Speeduino-) | Public | Legacy engine-control research snapshot. |
| [speeduino](https://github.com/SecureSupplies/speeduino) | Public | Upstream/fork engine-management project. |

### Public reference and discovery repositories

| Repository | Visibility | Purpose / classification |
|---|---|---|
| [awesome-agents](https://github.com/SecureSupplies/awesome-agents) | Public | AI-agent reference list; not an SSG operations app. |
| [awesome-agent-boards](https://github.com/SecureSupplies/awesome-agent-boards) | Public | Agent community/board reference list; not an SSG operations app. |
| [assets](https://github.com/SecureSupplies/assets) | Public | Public reference/fork repository; not an SSG operations dashboard. |

## 7. Portfolio maintenance rules

1. Keep this file and the README Start Here link as the public navigation entry point. Keep private audit, credentials, customer information, financial account data and internal security findings in authorised private systems only.
2. Change a status to **LIVE — VERIFIED** only after checking the exact production URL, current deploy, deployed commit and required application workflow. A successful GitHub Actions run is a code/CI signal, not production proof.
3. Every app dashboard should show the environment and build/commit. Every settings page must be authenticated, role-based, auditable and must not expose secrets in browser code.
4. Record the exact dashboard URL only after it has been opened and verified. If the app is local-only, write `LOCAL ONLY`; if the route is not built, write `NOT IMPLEMENTED`.
5. Do not change the existing `login.securesupplies.us` site or its forms as part of this directory update. The portal-to-directory navigation can be added later as a separate, tested change.
6. Recheck core project status at each release and update the date above. Do not infer registrations, verified owners, qualified leads, revenue or commissions from page views, GitHub traffic, clones, bot acknowledgements or repository counts.

---

*Maintained for Secure Supplies Group. This directory is a navigation and status register; it does not grant authority for financial actions, customer-data access, production deployments or live equipment control.*
