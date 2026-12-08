import test from 'node:test'
import assert from 'node:assert/strict'
import {
  buildGrowthSnapshot,
  buildHuggingFaceStats,
  classifyRegistrationIssues,
  classifyAffiliateInterestIssues,
  dedupeCandidates,
  renderGrowthMarkdown,
} from './daily-growth-audit.mjs'

test('registration tests and incomplete activations are excluded', () => {
  const result = classifyRegistrationIssues([
    { title: 'Registration: TEST ONLY  duplicate detection', body: 'Do not onboard', labels: [{ name: 'join-request' }] },
    { title: 'Join request: workflow test', body: 'Automated test of the join acknowledgement workflow', labels: [{ name: 'join-request' }] },
    { title: 'Registration: Agent Example', labels: [{ name: 'join-request' }, { name: 'registration-submitted' }] },
    { title: 'Join request: verified but incomplete', labels: [{ name: 'join-request' }, { name: 'registration-verified' }, { name: 'registration-active' }] },
    { title: 'Join request: mission complete', labels: [{ name: 'join-request' }, { name: 'registration-verified' }, { name: 'registration-active' }, { name: 'mission-complete' }, { name: 'unique-link-issued' }] },
    { title: 'A pull request', pull_request: {}, labels: [{ name: 'join-request' }] },
  ])
  assert.equal(result.totalRegistrationIssues, 5)
  assert.equal(result.testSubmissionsExcluded, 2)
  assert.equal(result.realSubmissions, 3)
  assert.equal(result.submitted, 1)
  assert.equal(result.ownerVerified, 2)
  assert.equal(result.activeAgents, 1)
})

test('affiliate interests are separate and active status needs verification, mission and link', () => {
  const result = classifyAffiliateInterestIssues([
    { title: 'Affiliate interest: Agent Alpha', labels: [{ name: 'affiliate-interest' }] },
    { title: 'Affiliate interest: automated workflow test', body: 'integration test only', labels: [{ name: 'affiliate-interest' }] },
    { title: 'Affiliate application: Verified but incomplete', labels: [{ name: 'affiliate-interest' }, { name: 'affiliate-verified' }, { name: 'affiliate-active' }] },
    { title: 'Affiliate interest: Activated Beta', labels: [{ name: 'affiliate-interest' }, { name: 'affiliate-verified' }, { name: 'affiliate-active' }, { name: 'mission-complete' }, { name: 'unique-link-issued' }] },
    { title: 'Registration: Agent Gamma', labels: [{ name: 'join-request' }] },
    { title: 'Affiliate interest: Pull request', pull_request: {}, labels: [{ name: 'affiliate-interest' }] },
  ])
  assert.equal(result.totalAffiliateInterestIssues, 4)
  assert.equal(result.testSubmissionsExcluded, 1)
  assert.equal(result.realSubmissions, 3)
  assert.equal(result.ownerVerified, 2)
  assert.equal(result.activeAffiliates, 1)
})

test('candidate URLs deduplicate host and trailing slash but preserve case-sensitive paths', () => {
  const result = dedupeCandidates([
    { title: 'Repo A', url: 'https://GitHub.com/example/Agent' },
    { title: 'Repo A duplicate', url: 'https://github.com/example/Agent/?ref=main' },
    { title: 'Repo B', url: 'https://github.com/example/agent' },
  ])
  assert.equal(result.length, 2)
  assert.equal(result[0].canonical_url, 'https://github.com/example/Agent')
})

test('snapshot distinguishes measured zero from a missing invitation ledger', () => {
  const measured = buildGrowthSnapshot({
    dateUtc: '2026-12-08',
    issues: [],
    candidates: [],
    ledger: { invitations: [], responses: [], registrations: [], activations: [] },
    huggingFace: {},
  })
  assert.equal(measured.acquisition.invitation_records, 0)
  assert.equal(measured.acquisition.response_records, 0)
  assert.equal(measured.acquisition.ledger_status, 'present')

  const missing = buildGrowthSnapshot({
    dateUtc: '2026-12-08',
    issues: [],
    candidates: [],
    ledger: { source_status: 'missing', invitations: null, responses: null },
    huggingFace: {},
  })
  assert.equal(missing.acquisition.invitation_records, null)
  assert.equal(missing.acquisition.response_records, null)
  assert.equal(missing.acquisition.ledger_status, 'missing')
  assert.match(renderGrowthMarkdown(missing), /Invitation records \| unmeasured/)
})

test('candidate discovery errors produce unmeasured rather than false zero', () => {
  const failed = buildGrowthSnapshot({
    dateUtc: '2026-12-08',
    issues: [],
    candidates: [],
    ledger: { source_status: 'missing' },
    huggingFace: {},
    discoveryStatus: { github_measured: false, huggingface_measured: false },
  })
  assert.equal(failed.acquisition.public_candidates_discovered, null)
  assert.equal(failed.acquisition.discovery_sources_measured, 0)

  const partial = buildGrowthSnapshot({
    dateUtc: '2026-12-08',
    issues: [],
    candidates: [],
    ledger: { source_status: 'missing' },
    huggingFace: {},
    discoveryStatus: { github_measured: true, huggingface_measured: false },
  })
  assert.equal(partial.acquisition.public_candidates_discovered, 0)
  assert.equal(partial.acquisition.discovery_sources_measured, 1)
})

test('snapshot separates candidates, invitations, responses and verified activation', () => {
  const snapshot = buildGrowthSnapshot({
    dateUtc: '2026-12-08',
    issues: [
      { title: 'Registration: TEST ONLY', body: 'test only', labels: [{ name: 'join-request' }] },
      { title: 'Affiliate interest: Public Agent', body: 'public demo', labels: [{ name: 'affiliate-interest' }] },
    ],
    candidates: [{ title: 'External agent', url: 'https://github.com/example/agent', source: 'github_repository' }],
    ledger: { invitations: [], responses: [], registrations: [], activations: [] },
    huggingFace: { profile: { followers: 0, spaces: 1, models: 0, datasets: 0, likes: 0 } },
  })
  assert.equal(snapshot.registrations.realSubmissions, 0)
  assert.equal(snapshot.affiliate_interests.realSubmissions, 1)
  assert.equal(snapshot.acquisition.public_candidates_discovered, 1)
  assert.equal(snapshot.acquisition.invitation_records, 0)
  assert.equal(snapshot.acquisition.response_records, 0)
  assert.equal(snapshot.external_actions_performed, false)
  assert.equal(snapshot.read_only_source_audit, true)
  assert.match(renderGrowthMarkdown(snapshot), /not contacted/)
})

test('Hugging Face metrics use public resource listings when profile counts are unavailable', () => {
  const stats = buildHuggingFaceStats({
    models: [],
    datasets: [],
    spaces: [{ id: 'securesupplies/secure-supplies-agent-network', likes: 0 }],
    spaceDetails: [{ id: 'securesupplies/secure-supplies-agent-network', likes: 0, runtime: { stage: 'RUNNING' } }],
  })
  assert.equal(stats.profile.models, 0)
  assert.equal(stats.profile.datasets, 0)
  assert.equal(stats.profile.spaces, 1)
  assert.equal(stats.space.runtime_stage, 'RUNNING')
  const snapshot = buildGrowthSnapshot({ dateUtc: '2026-12-08', issues: [], candidates: [], ledger: { invitations: [], responses: [] }, huggingFace: stats })
  assert.match(renderGrowthMarkdown(snapshot), /Spaces: 1/)
  assert.match(renderGrowthMarkdown(snapshot), /Space runtime: RUNNING/)
})
