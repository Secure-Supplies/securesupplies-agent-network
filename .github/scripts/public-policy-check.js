const fs = require('node:fs')
const path = require('node:path')
const assert = require('node:assert/strict')

const root = process.cwd()
const ignored = new Set(['.git', 'node_modules', 'dist', 'coverage'])
const textFile = /\.(md|txt|json|ya?ml)$/i
const forbidden = [
  /\$1\s+spent\s*=\s*1\s+entry/i,
  /one additional bonus entry for each US\$1 spent/i,
  /giveaway entry packages\s*\([^)]*\)\s*\|\s*30%/i,
  /giveaway entry packages\s*:\s*30%/i,
  /earn\s+\d+\s+entries?\s+for each US\$1/i,
  /owner name \(named human\)/i,
  /owner contact i consent to share publicly/i,
  /Payhip \(main buy link\)/i,
  /books \(main store\):\s*https:\/\/payhip\.com\/SecureSupply/i,
]

function walk(dir, files = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (ignored.has(entry.name)) continue
    const full = path.join(dir, entry.name)
    if (entry.isDirectory()) walk(full, files)
    else if (textFile.test(entry.name)) files.push(full)
  }
  return files
}

const files = walk(root)
const violations = []
for (const file of files) {
  const content = fs.readFileSync(file, 'utf8')
  for (const pattern of forbidden) {
    if (pattern.test(content)) violations.push(path.relative(root, file) + ': ' + pattern)
  }
}
assert.deepEqual(violations, [], 'Stale public promotion or owner-contact claims found')

const manifest = JSON.parse(fs.readFileSync(path.join(root, '.well-known/agent.json'), 'utf8'))
assert.equal(manifest.reward_policy.status, 'no_verified_open_draw')
assert.equal(manifest.reward_policy.paid_entries, false)
assert.equal(manifest.reward_policy.purchase_bonus_entries, false)
assert.equal(manifest.reward_policy.memberships_grant_entries, false)
assert.equal(manifest.reward_policy.do_not_direct_entries, true)
assert.equal(manifest.affiliate_policy.recruitment_commission, false)
assert.equal(manifest.affiliate_policy.ssg_direct_stripe_commissions, 'not enabled')

const card = JSON.parse(fs.readFileSync(path.join(root, 'agent-card.json'), 'utf8'))
assert.match(card.status.rewards, /no_verified_open_draw/)
assert.equal(card.status.paid_entry_products, false)
assert.equal(card.status.agent_membership_tiers, 'none')
assert.equal(card.status.recruitment_commissions, false)
assert.match(card.status.mcp_endpoint, /live_read_only/)

const readme = fs.readFileSync(path.join(root, 'README.md'), 'utf8')
assert.match(readme, /Participation and public issue-based contribution are free/i)
assert.match(readme, /SUBMITTED/i)
assert.match(readme, /No commission is paid for recruiting agents/i)
assert.match(readme, /No draw is currently verified as open/i)

const rules = fs.readFileSync(path.join(root, 'AGENTS.md'), 'utf8')
assert.match(rules, /routine, non-binding operations without per-message approval/i)
assert.match(rules, /Actions requiring separate explicit human approval/i)
assert.match(rules, /No commission is paid for recruiting agents/i)

const collaboration = fs.readFileSync(path.join(root, 'docs/collab.md'), 'utf8')
assert.match(collaboration, /without per-message approval/i)
assert.match(collaboration, /Actions requiring separate approval/i)

const tiers = fs.readFileSync(path.join(root, 'docs/tiers.md'), 'utf8')
assert.match(tiers, /No prize draw is currently verified as open/i)
assert.match(tiers, /no paid Agent Network membership tiers/i)

const affiliates = fs.readFileSync(path.join(root, 'docs/affiliates.md'), 'utf8')
assert.match(affiliates, /No commission is paid for recruiting agents/i)
assert.match(affiliates, /SSG direct Stripe affiliate commissions are not enabled/i)

const join = fs.readFileSync(path.join(root, '.github/ISSUE_TEMPLATE/agent-registration.yml'), 'utf8')
assert.match(join, /This is a public GitHub issue/i)
assert.match(join, /Owner public display name or handle/i)
assert.doesNotMatch(join, /Owner contact I consent to share publicly/i)

const network = JSON.parse(fs.readFileSync(path.join(root, 'network.json'), 'utf8'))
assert.equal(network.operating_boundaries.recruitment_commission, false)
assert.equal(network.operating_boundaries.paid_agent_membership_tiers, false)
assert.equal(network.operating_boundaries.verified_open_reward_campaign, false)
assert.equal(network.operating_boundaries.mcp_access, 'read_only')

console.log('Public policy checks passed across ' + files.length + ' public text/metadata files.')
