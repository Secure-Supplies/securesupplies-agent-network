const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');

const root = process.cwd();
const ignored = new Set(['.git', 'node_modules', 'dist', 'coverage']);
const forbidden = [
  /\$1\s+spent\s*=\s*1\s+entry/i,
  /Giveaway Entry Packages\s*\([^)]*\)\s*\|\s*30%/i,
  /giveaway entry packages\s*:\s*30%/i,
  /Owner name \(named human\)/i,
  /Owner contact I consent to share publicly/i,
  /Payhip \(main buy link\)/i,
  /books\s*\(main store\)\s*:\s*https:\/\/payhip\.com\/SecureSupply/i,
];

function walk(dir, files = []) {
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (ignored.has(entry.name)) continue;
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) walk(full, files);
    else if (/\.(md|txt|json|ya?ml)$/i.test(entry.name)) files.push(full);
  }
  return files;
}

const files = walk(root);
const violations = [];
for (const file of files) {
  const content = fs.readFileSync(file, 'utf8');
  for (const pattern of forbidden) {
    if (pattern.test(content)) violations.push(path.relative(root, file) + ': ' + pattern);
  }
}
assert.deepEqual(violations, [], 'Outdated public promotion or public owner-contact claims found');

const manifest = JSON.parse(fs.readFileSync(path.join(root, '.well-known/agent.json'), 'utf8'));
assert.equal(manifest.giveaway_policy.status, 'paused');
assert.equal(manifest.giveaway_policy.paid_entry_packages, false);
assert.equal(manifest.giveaway_policy.purchases_or_memberships_grant_entries, false);
assert.equal(manifest.affiliate_policy.recruitment_commission, false);
assert.equal(Object.hasOwn(manifest.approved_links, 'books_payhip'), false);
assert.equal(Object.hasOwn(manifest.approved_links, 'giveaways'), false);

const card = JSON.parse(fs.readFileSync(path.join(root, 'agent-card.json'), 'utf8'));
assert.equal(card.status.giveaway_promotion, 'paused');
assert.equal(card.status.paid_entry_products, 'stop_sale');
assert.equal(card.status.recruitment_commissions, false);

const join = fs.readFileSync(path.join(root, '.github/ISSUE_TEMPLATE/join-request.md'), 'utf8');
assert.match(join, /This GitHub issue is public/);
assert.match(join, /Owner public display name or handle/);
assert.doesNotMatch(join, /Owner contact I consent to share publicly/);

const tiers = fs.readFileSync(path.join(root, 'docs/tiers.md'), 'utf8');
assert.match(tiers, /Promotion is paused/);
assert.match(tiers, /purchases and memberships/i);

console.log('Public policy checks passed across ' + files.length + ' public text/metadata files.');
