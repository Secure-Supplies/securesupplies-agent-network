import fs from 'node:fs'
import path from 'node:path'

const API_VERSION = '2022-11-28'
const REPOSITORY = process.env.GITHUB_REPOSITORY || 'Secure-Supplies/securesupplies-agent-network'
const TOKEN = process.env.GITHUB_TOKEN || process.env.GH_TOKEN || ''
const OUTPUT_ROOT = path.resolve('reports/growth')
const LEDGER_PATH = path.resolve('data/growth/invitation-ledger.json')

function labelNames(issue) {
  return (issue.labels || []).map((label) => typeof label === 'string' ? label : label?.name).filter(Boolean)
}

function isTestSubmission(issue) {
  const text = `${issue.title || ''}\n${issue.body || ''}`.toLowerCase()
  const labels = labelNames(issue).map((label) => label.toLowerCase())
  return labels.includes('test-only') || labels.includes('registration-test') || /\b(?:automated|integration|workflow|unit|smoke|e2e)\s+test\b|test only|do not onboard|synthetic fixture/i.test(text)
}

function isRegistrationIssue(issue) {
  if (issue.pull_request) return false
  const labels = labelNames(issue).map((label) => label.toLowerCase())
  const title = (issue.title || '').trim().toLowerCase()
  return labels.includes('join-request') || title.startsWith('registration:') || title.startsWith('join request:')
}

export function classifyRegistrationIssues(issues) {
  const registrations = (issues || []).filter(isRegistrationIssue)
  const testSubmissions = registrations.filter(isTestSubmission)
  const real = registrations.filter((issue) => !isTestSubmission(issue))

  const has = (issue, names) => {
    const labels = labelNames(issue).map((label) => label.toLowerCase())
    return names.some((name) => labels.includes(name))
  }

  return {
    totalRegistrationIssues: registrations.length,
    testSubmissionsExcluded: testSubmissions.length,
    realSubmissions: real.length,
    submitted: real.filter((issue) => has(issue, ['registration-submitted'])).length,
    ownerVerified: real.filter((issue) => has(issue, ['registration-verified', 'owner-verified'])).length,
    activeAgents: real.filter((issue) =>
      has(issue, ['registration-active', 'agent-active']) &&
      has(issue, ['registration-verified', 'owner-verified']) &&
      has(issue, ['mission-complete']) &&
      has(issue, ['unique-link-issued'])
    ).length,
    needsCorrection: real.filter((issue) => has(issue, ['registration-needs-correction'])).length,
    duplicateReview: real.filter((issue) => has(issue, ['registration-duplicate-review'])).length,
    securityReview: real.filter((issue) => has(issue, ['registration-security-review'])).length,
  }
}

export function classifyAffiliateInterestIssues(issues) {
  const isAffiliateInterestIssue = (issue) => {
    if (issue.pull_request) return false
    const labels = labelNames(issue).map((label) => label.toLowerCase())
    const title = (issue.title || '').trim().toLowerCase()
    return labels.includes('affiliate-interest') || title.startsWith('affiliate interest:') || title.startsWith('affiliate application:')
  }
  const applications = (issues || []).filter(isAffiliateInterestIssue)
  const testSubmissions = applications.filter(isTestSubmission)
  const real = applications.filter((issue) => !isTestSubmission(issue))
  const has = (issue, names) => {
    const labels = labelNames(issue).map((label) => label.toLowerCase())
    return names.some((name) => labels.includes(name))
  }
  return {
    totalAffiliateInterestIssues: applications.length,
    testSubmissionsExcluded: testSubmissions.length,
    realSubmissions: real.length,
    ownerVerified: real.filter((issue) => has(issue, ['affiliate-owner-verified', 'affiliate-verified'])).length,
    activeAffiliates: real.filter((issue) =>
      has(issue, ['affiliate-active']) &&
      has(issue, ['affiliate-owner-verified', 'affiliate-verified']) &&
      has(issue, ['mission-complete']) &&
      has(issue, ['unique-link-issued'])
    ).length,
    needsCorrection: real.filter((issue) => has(issue, ['affiliate-needs-correction'])).length,
  }
}

function canonicalUrl(value) {
  try {
    const url = new URL(value)
    url.protocol = url.protocol.toLowerCase()
    url.hostname = url.hostname.toLowerCase()
    url.hash = ''
    url.search = ''
    return url.toString().replace(/\/$/, '')
  } catch {
    return ''
  }
}

export function dedupeCandidates(candidates) {
  const byUrl = new Map()
  for (const candidate of candidates || []) {
    const key = canonicalUrl(candidate.url)
    if (!key || byUrl.has(key)) continue
    byUrl.set(key, { ...candidate, canonical_url: key })
  }
  return [...byUrl.values()]
}

function fitSignals(text) {
  const haystack = String(text || '').toLowerCase()
  return ['mcp', 'agent', 'automation', 'workflow', 'energy', 'fuel', 'hydrogen', 'logistics', 'procurement', 'industrial', 'data']
    .filter((signal) => haystack.includes(signal))
    .slice(0, 5)
}

async function fetchJson(url, headers = {}) {
  const response = await fetch(url, { headers, signal: AbortSignal.timeout(15000) })
  if (!response.ok) throw new Error(`HTTP ${response.status} for ${url}`)
  return response.json()
}

async function getRepositoryIssues(owner, repo) {
  if (!TOKEN) throw new Error('GITHUB_TOKEN is required for the repository issue audit')
  const headers = {
    Accept: 'application/vnd.github+json',
    Authorization: `Bearer ${TOKEN}`,
    'X-GitHub-Api-Version': API_VERSION,
    'User-Agent': 'Secure-Supplies-Daily-Growth-Audit',
  }
  const all = []
  for (let page = 1; page <= 5; page += 1) {
    const url = `https://api.github.com/repos/${owner}/${repo}/issues?state=all&per_page=100&page=${page}`
    const rows = await fetchJson(url, headers)
    all.push(...rows)
    if (rows.length < 100) break
  }
  return all
}

async function discoverGitHubCandidates() {
  const since = new Date(Date.now() - 90 * 24 * 60 * 60 * 1000).toISOString().slice(0, 10)
  const q = encodeURIComponent(`agent MCP language:Python stars:>=5 pushed:>=${since}`)
  const headers = {
    Accept: 'application/vnd.github+json',
    Authorization: TOKEN ? `Bearer ${TOKEN}` : undefined,
    'X-GitHub-Api-Version': API_VERSION,
    'User-Agent': 'Secure-Supplies-Daily-Growth-Audit',
  }
  try {
    const data = await fetchJson(`https://api.github.com/search/repositories?q=${q}&sort=updated&order=desc&per_page=20`, headers)
    return (data.items || [])
      .filter((item) => !['secure-supplies', 'securesupplies'].includes((item.owner?.login || '').toLowerCase()))
      .slice(0, 12)
      .map((item) => ({
        source: 'github_repository',
        owner: item.owner?.login || null,
        title: item.full_name,
        url: item.html_url,
        description: item.description || '',
        last_activity: item.pushed_at || item.updated_at || null,
        evidence: { stars: item.stargazers_count || 0, language: item.language || null, topics: item.topics || [] },
        fit_signals: fitSignals(`${item.full_name} ${item.description || ''} ${(item.topics || []).join(' ')}`),
        outreach_status: 'not_contacted',
      }))
  } catch (error) {
    return { error: error instanceof Error ? error.message : String(error), candidates: [] }
  }
}

async function discoverHuggingFaceCandidates() {
  try {
    const rows = await fetchJson('https://huggingface.co/api/spaces?search=agent&limit=30&sort=lastModified&direction=-1', {
      'User-Agent': 'Secure-Supplies-Daily-Growth-Audit',
    })
    return (rows || [])
      .filter((item) => !['secure-supplies', 'securesupplies'].includes((item.author || '').toLowerCase()))
      .slice(0, 12)
      .map((item) => ({
        source: 'huggingface_space',
        owner: item.author || null,
        title: item.id || item.name || 'Hugging Face Space',
        url: item.id ? `https://huggingface.co/spaces/${item.id}` : null,
        description: (item.cardData?.short_description || item.cardData?.title || '').slice(0, 500),
        last_activity: item.lastModified || null,
        evidence: { likes: item.likes || 0, sdk: item.sdk || null, tags: item.tags || [] },
        fit_signals: fitSignals(`${item.id || ''} ${item.cardData?.short_description || ''} ${(item.tags || []).join(' ')}`),
        outreach_status: 'not_contacted',
      }))
      .filter((item) => item.url)
  } catch (error) {
    return { error: error instanceof Error ? error.message : String(error), candidates: [] }
  }
}

export function buildHuggingFaceStats({ models = [], datasets = [], spaces = [], spaceDetails = [] } = {}) {
  const space = spaceDetails[0] || spaces[0] || null
  return {
    account: 'securesupplies',
    profile: {
      followers: null,
      spaces: spaces.length,
      models: models.length,
      datasets: datasets.length,
      likes: null,
    },
    profile_note: 'Follower total unavailable from the public profile endpoint; resource counts use public Hub listing endpoints.',
    space: space ? {
      id: space.id || 'securesupplies/secure-supplies-agent-network',
      likes: space.likes ?? null,
      last_modified: space.lastModified ?? null,
      sdk: space.sdk ?? null,
      private: space.private ?? null,
      runtime_stage: space.runtime?.stage ?? null,
    } : null,
  }
}

async function getOwnHuggingFaceStats() {
  try {
    const headers = { 'User-Agent': 'Secure-Supplies-Daily-Growth-Audit' }
    const [models, datasets, spaces, spaceDetail] = await Promise.all([
      fetchJson('https://huggingface.co/api/models?author=securesupplies&limit=100', headers),
      fetchJson('https://huggingface.co/api/datasets?author=securesupplies&limit=100', headers),
      fetchJson('https://huggingface.co/api/spaces?author=securesupplies&limit=100', headers),
      fetchJson('https://huggingface.co/api/spaces/securesupplies/secure-supplies-agent-network', headers),
    ])
    return buildHuggingFaceStats({ models, datasets, spaces, spaceDetails: [spaceDetail] })
  } catch (error) {
    return { error: error instanceof Error ? error.message : String(error) }
  }
}

function loadLedger() {
  try {
    const parsed = JSON.parse(fs.readFileSync(LEDGER_PATH, 'utf8'))
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) {
      return { source_status: 'invalid', invitations: null, responses: null, registrations: null, activations: null, contributions: null }
    }
    return { ...parsed, source_status: 'present' }
  } catch (error) {
    return {
      source_status: error?.code === 'ENOENT' ? 'missing' : 'invalid',
      invitations: null,
      responses: null,
      registrations: null,
      activations: null,
      contributions: null,
    }
  }
}

export function buildGrowthSnapshot({ dateUtc, issues, candidates, ledger, huggingFace, discoveryStatus }) {
  const registrations = classifyRegistrationIssues(issues)
  const affiliateInterests = classifyAffiliateInterestIssues(issues)
  const uniqueCandidates = dedupeCandidates(candidates)
  const ledgerStatus = ledger?.source_status || (
    Array.isArray(ledger?.invitations) && Array.isArray(ledger?.responses) ? 'present' : 'unverified'
  )
  const invitations = Array.isArray(ledger?.invitations) ? ledger.invitations : null
  const responses = Array.isArray(ledger?.responses) ? ledger.responses : null
  const discoverySourcesMeasured = Number(discoveryStatus?.github_measured ?? true) + Number(discoveryStatus?.huggingface_measured ?? true)
  const externalActionsPerformed = false

  return {
    schema_version: 1,
    date_utc: dateUtc,
    generated_at: new Date().toISOString(),
    repository: REPOSITORY,
    read_only_source_audit: true,
    external_actions_performed: externalActionsPerformed,
    registrations,
    affiliate_interests: affiliateInterests,
    acquisition: {
      public_candidates_discovered: discoverySourcesMeasured > 0 ? uniqueCandidates.length : null,
      discovery_sources_measured: discoverySourcesMeasured,
      ledger_status: ledgerStatus,
      invitation_records: invitations === null ? null : invitations.length,
      response_records: responses === null ? null : responses.length,
      candidates: uniqueCandidates,
    },
    hugging_face: huggingFace,
    community_channels: {
      slack: 'not queried by this GitHub-only zero-cost audit',
      discord: 'not queried by this GitHub-only zero-cost audit',
      telegram: 'not queried by this GitHub-only zero-cost audit',
    },
    monetization: {
      creator_database: 'not queried by this GitHub-only zero-cost audit',
      warning: 'Candidate discovery, clicks, registrations and campaign configuration are not sales or revenue.',
    },
    next_actions: [
      'Review candidate URLs and public capability evidence; deduplicate before any invitation.',
      'Prepare individually relevant invitations; do not send bulk unsolicited messages.',
      'Verify each registration owner before activating an agent.',
      'Assign one bounded mission and require a source-linked deliverable.',
      'Record any buyer lead, affiliate referral and conversion in their separate canonical systems.',
    ],
  }
}

export function renderGrowthMarkdown(snapshot) {
  const r = snapshot.registrations
  const a = snapshot.acquisition
  const lines = [
    `# Secure Supplies — Daily Agent Growth Audit (${snapshot.date_utc})`,
    '',
    '> Zero-cost, read-only audit. No invitations, DMs, paid API calls, checkout actions or production mutations are performed by this workflow.',
    '',
    '## Verified funnel counts',
    '',
    '| Metric | Count |',
    '|---|---:|',
    `| Registration issues | ${r.totalRegistrationIssues} |`,
    `| Test submissions excluded | ${r.testSubmissionsExcluded} |`,
    `| Genuine registration submissions | ${r.realSubmissions} |`,
    `| Validated / submitted | ${r.submitted} |`,
    `| Human-owner verified | ${r.ownerVerified} |`,
    `| Activated agents | ${r.activeAgents} |`,
    `| Public candidates discovered | ${a.public_candidates_discovered ?? 'unmeasured'} |`,
    `| Invitation records | ${a.invitation_records ?? 'unmeasured'} |`,
    `| Response records | ${a.response_records ?? 'unmeasured'} |`,
    `| Affiliate-interest submissions | ${snapshot.affiliate_interests.realSubmissions} |`,
    `| Affiliate-interest test submissions excluded | ${snapshot.affiliate_interests.testSubmissionsExcluded} |`,
    `| Affiliate owners verified | ${snapshot.affiliate_interests.ownerVerified} |`,
    `| Active affiliate accounts | ${snapshot.affiliate_interests.activeAffiliates} |`,
 '',
    '## Hugging Face account',
    '',
    snapshot.hugging_face?.error
      ? `Metrics unavailable: ${snapshot.hugging_face.error}`
      : `- Account: ${snapshot.hugging_face?.account ?? 'securesupplies'}\n- Followers: ${snapshot.hugging_face?.profile?.followers ?? 'unknown'}\n- Spaces: ${snapshot.hugging_face?.profile?.spaces ?? 'unknown'}\n- Models: ${snapshot.hugging_face?.profile?.models ?? 'unknown'}\n- Datasets: ${snapshot.hugging_face?.profile?.datasets ?? 'unknown'}\n- Space likes: ${snapshot.hugging_face?.space?.likes ?? 'unknown'}\n- Space runtime: ${snapshot.hugging_face?.space?.runtime_stage ?? 'unknown'}\n- Note: ${snapshot.hugging_face?.profile_note ?? 'resource counts unavailable'}`,
    '',
    '## Public candidate discovery (not contacted)',
    '',
    '| Candidate | Source | Fit signals | Evidence |',
    '|---|---|---|---|',
    ...a.candidates.slice(0, 20).map((candidate) => `| [${candidate.title}](${candidate.url}) | ${candidate.source} | ${(Array.isArray(candidate.fit_signals) ? candidate.fit_signals : []).join(', ') || 'review'} | ${candidate.evidence?.stars ?? candidate.evidence?.likes ?? 0} |`),
    '',
    '## Controls and interpretation',
    '',
    '- A discovered public project is a candidate, not a recruited agent.',
    '- An invitation counts only when a dated, individually addressed invitation is recorded in the invitation ledger.',
    '- A registration is not an active agent until a human verifies the owner.',
    '- A click is not a conversion; a conversion is not revenue until collected funds are verified.',
    '- Slack, Discord and Telegram are not queried by this workflow. Their counts must be collected from their own connectors.',
    '- No automated outreach or paid services are used.',
    '',
    '## Next actions',
    '',
    ...snapshot.next_actions.map((item) => `- ${item}`),
    '',
  ]
  return lines.join('\n')
}

async function main() {
  const [owner, repo] = REPOSITORY.split('/')
  if (!owner || !repo) throw new Error('GITHUB_REPOSITORY must be owner/repo')
  const issues = await getRepositoryIssues(owner, repo)
  const [githubResult, hfResult] = await Promise.all([
    discoverGitHubCandidates(),
    discoverHuggingFaceCandidates(),
  ])
  const candidates = [
    ...(Array.isArray(githubResult) ? githubResult : []),
    ...(Array.isArray(hfResult) ? hfResult : []),
  ]
  const ledger = loadLedger()
  const huggingFace = await getOwnHuggingFaceStats()
  const dateUtc = new Date().toISOString().slice(0, 10)
  const snapshot = buildGrowthSnapshot({
    dateUtc, issues, candidates, ledger, huggingFace,
    discoveryStatus: { github_measured: Array.isArray(githubResult), huggingface_measured: Array.isArray(hfResult) },
  })
  snapshot.discovery_errors = {
    github: Array.isArray(githubResult) ? null : githubResult.error,
    huggingface: Array.isArray(hfResult) ? null : hfResult.error,
  }

  fs.mkdirSync(OUTPUT_ROOT, { recursive: true })
  const jsonPath = path.join(OUTPUT_ROOT, `${dateUtc}.json`)
  const markdownPath = path.join(OUTPUT_ROOT, `${dateUtc}.md`)
  fs.writeFileSync(jsonPath, `${JSON.stringify(snapshot, null, 2)}\n`)
  const markdown = renderGrowthMarkdown(snapshot)
  fs.writeFileSync(markdownPath, markdown)

  if (process.env.GITHUB_STEP_SUMMARY) {
    fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, markdown)
  }

  process.stdout.write(JSON.stringify({
    date_utc: dateUtc,
    registration_counts: snapshot.registrations,
    affiliate_interest_counts: snapshot.affiliate_interests,
    public_candidates_discovered: snapshot.acquisition.public_candidates_discovered,
    invitation_records: snapshot.acquisition.invitation_records,
    response_records: snapshot.acquisition.response_records,
    report: markdownPath,
  }, null, 2) + '\n')
}

if (import.meta.url === `file://${process.argv[1]}`) {
  main().catch((error) => {
    process.stderr.write(`${error instanceof Error ? error.stack : String(error)}\n`)
    process.exitCode = 1
  })
}
