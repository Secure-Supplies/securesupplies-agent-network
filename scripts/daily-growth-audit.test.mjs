import test from 'node:test'
import assert from 'node:assert/strict'
import {
  buildGrowthSnapshot,
  classifyRegistrationIssues,
  dedupeCandidates,
  renderGrowthMarkdown,
} from './daily-growth-audit.mjs'

test('test-only registration issues are excluded from genuine agent counts', () => {
  const result = classifyRegistrationIssues([
    { title: 'Registration: TEST ONLY — duplicate detection', body: 'Do not onboard', labels: [{ name: 'join-request' }] },
    { title: 'Join request: workflow test', body: 'Automated test of the join acknowledgement workflow — safe to close.', labels: [{ name: 'join-request' }] },
    { title: 'Registration: Agent Example', body: 'Public project URL', labels: [{ name: 'join-request' }, { name: 'registration-submitted' }] },
    { title: 'Join request: Owner verified agent', body: 'Capability proof', labels: [{ name: 'join-request' }, { name: 'registration-verified' }, { name: 'registration-active' }] },
    { title: 'A pull request', pull_request: {}, labels: [{ name: 'join-request' }] },
  ])

  assert.equal(result.totalRegistrationIssues, 4)
  assert.equal(result.testSubmissionsExcluded, 2)
  assert.equal(result.realSubmissions, 2)
  assert.equal(result.submitted, 1)
  assert.equal(result.ownerVerified, 1)
  assert.equal(result.activeAgents, 1)
})

test('candidate discovery deduplicates canonical public URLs', () => {
  const result = dedupeCandidates([
    { title: 'Repo A', url: 'https://github.com/example/agent' },
    { title: 'Repo A duplicate', url: 'https://github.com/example/agent/' },
    { title: 'Repo B', url: 'https://huggingface.co/spaces/example/agent?ref=main' },
  ])

  assert.equal(result.length, 2)
  assert.equal(result[0].canonical_url, 'https://github.com/example/agent')
})

test('snapshot separates discovery, invitation, response and activation counts', () => {
  const snapshot = buildGrowthSnapshot({
    dateUtc: '2026-12-07',
    issues: [{ title: 'Registration: TEST ONLY', body: 'test only', labels: [{ name: 'join-request' }] }],
    candidates: [{ title: 'External agent', url: 'https://github.com/example/agent', source: 'github_repository' }],
    ledger: { invitations: [], responses: [], registrations: [], activations: [] },
    huggingFace: { profile: { followers: 0, spaces: 1, models: 0, datasets: 0, likes: 0 } },
  })

  assert.equal(snapshot.registrations.realSubmissions, 0)
  assert.equal(snapshot.acquisition.public_candidates_discovered, 1)
  assert.equal(snapshot.acquisition.invitation_records, 0)
  assert.equal(snapshot.acquisition.response_records, 0)
  assert.equal(snapshot.external_actions_performed, false)
  assert.equal(snapshot.read_only_source_audit, true)
  assert.match(renderGrowthMarkdown(snapshot), /not contacted/)
  assert.match(renderGrowthMarkdown(snapshot), /review/)
})
