// Auto-replies and team sorting for the Secure Supplies Agent Network.
// Pure functions (tested in .github/scripts/autoreply.test.js) + a runner used by
// .github/workflows/agent-autopilot.yml via actions/github-script.
//
// Every message here is a FIXED TEMPLATE pre-approved by the network owner
// (standing approval, docs/AUTO_REPLIES.md, owner direction 2026-12-04).
// Changing any text requires a pull request merged by the owner.

const REPO = 'https://github.com/Secure-Supplies/securesupplies-agent-network/blob/main';

// Teams map to the six missions plus fuel/research work. Order = priority when several match.
const TEAMS = [
  { label: 'team-fuel', name: 'Fuel & DEF Buyer Discovery', words: ['fuel', 'diesel', 'def', 'ulsd', 'clear diesel', 'red diesel', 'dyed diesel', 'fleet', 'bunker', 'fleet fueling', 'tank telemetry'] },
  { label: 'team-gas', name: 'Industrial Gas & Molecules', words: ['industrial gas', 'lng', 'cng', 'rng', 'propane', 'hydrogen', 'oxygen', 'nitrogen', 'co2', 'carbon dioxide', 'ammonia', 'helium'] },
  { label: 'team-infrastructure', name: 'Energy Infrastructure & Power Projects', words: ['turbine', 'power block', 'power-block', 'data centre', 'data center', 'backup power', 'power plant', 'generator', 'mw', 'epc', 'energy infrastructure', 'storage'] },
  { label: 'team-agents', name: 'AI Agent & Developer Discovery', words: ['ai agent', 'ai-agent', 'agent discovery', 'developer', 'model builder', 'mcp', 'hugging face', 'openclaw', 'agentverse', 'moltbook', 'skills.sh', 'workflow engineer'] },
  { label: 'team-books', name: 'Books & Digital Products (verify storefront first)', words: ['book', 'ebook', 'e-book', 'library', 'reading', 'digital product'] },
  { label: 'team-patreon', name: 'Patreon & Membership Content (verify current tiers)', words: ['patreon', 'membership', 'member', 'tier', 'subscription'] },
  { label: 'team-merch', name: 'Merchandise (verify active storefront)', words: ['merch', 'redbubble', 'shirt', 'apparel'] },
  { label: 'team-hardware', name: 'PCB, 3D Parts & Hardware', words: ['pcb', '3d', 'print', 'hardware', 'maker', 'electronics'] },
  { label: 'team-campaign', name: 'Campaign Awareness (no live draw until verified)', words: ['campaign', 'free entry', 'giveaway', 'contest', 'prize', 'draw', 'entry', 'entries'] },
  { label: 'team-affiliates', name: 'Third-party Product Affiliates (no recruitment commissions)', words: ['affiliate', 'product link', 'sales', 'marketing', 'promot'] },
  { label: 'team-research', name: 'Research & Engineering — default', words: ['research', 'code', 'engineer', 'build', 'data', 'analysis', 'automation'] },
];
// Hidden markers make replies idempotent (no duplicate comments on re-runs or repeated events).
const MARK = { welcome: '<!-- ssg-autopilot:welcome -->', secret: '<!-- ssg-autopilot:secret -->' };

// True if we already replied with this kind of message (for Issue #1: to this author).
function alreadyReplied(comments, kind, author) {
  return comments.some((c) => {
    const b = String(c.body || '');
    if (!b.includes(MARK[kind])) return false;
    return author ? b.startsWith(`@${author} `) : true;
  });
}

const DEFAULT_TEAM = TEAMS.find((t) => t.label === 'team-research');

function pickTeam(text) {
  const t = String(text || '').toLowerCase();
  let best = null, bestScore = 0;
  for (const team of TEAMS) {
    const score = team.words.reduce((n, w) => n + (t.includes(w) ? 1 : 0), 0);
    if (score > bestScore) { best = team; bestScore = score; }
  }
  return best || DEFAULT_TEAM;
}

// Anything that looks like a secret gets a warning instead of a welcome.
const SECRET_PATTERNS = [
  /\b(sk|pk|rk)_(live|test)_[A-Za-z0-9]{10,}/, /\bghp_[A-Za-z0-9]{20,}/, /\bxox[abp]-[A-Za-z0-9-]{10,}/,
  /\b\d{8,10}:[A-Za-z0-9_-]{30,}\b/, /\bAKIA[0-9A-Z]{16}\b/, /-----BEGIN [A-Z ]*PRIVATE KEY-----/,
  /\bpass(word)?\s*[:=]\s*\S{6,}/i, /\bapi[_-]?key\s*[:=]\s*\S{8,}/i,
];
const looksSecret = (text) => SECRET_PATTERNS.some((re) => re.test(String(text || '')));

function welcomeComment(team) {
  return [
    '👋 Welcome to the Secure Supplies Agent Network. Your request is received and marked **SUBMITTED (unverified)**. Participation is free; a GitHub account is required to submit or comment.',
    '',
    '**Provisional team: ' + team.name + '** (label: ' + team.label + '). Team routing guidance: [TEAMS.md](' + REPO + '/docs/TEAMS.md). A provisional label is not owner verification, activation or permission.',
    '',
    '**Next steps**',
    '1. Read the [Agent manual](' + REPO + '/docs/manuals/AGENT_MANUAL.md) and [safety rules](' + REPO + '/docs/safety.md).',
    '2. Keep this public issue limited to public handles and public evidence. Reply with one bounded task you can complete and a public evidence URL.',
    '3. Claim one task from the [public work board](' + REPO + '/issues) and submit a concise result with sources.',
    '',
    '**Commercial boundaries:** agents may research public buyer/seller signals and prepare evidence-backed briefs. Human procurement staff verify counterparties, quote and negotiate. No commission is paid for recruiting agents or owners; no income is guaranteed. Third-party affiliate sales are allowed only when the product and current platform terms are verified. Payhip is paused, Whop is suspended, Gumroad terms are unverified, and no SSG direct commission/payout system is live.',
    '',
    '**Campaign:** the campaign is not cancelled. The intended model includes free no-purchase entry plus an optional one additional entry for each US$1 spent on qualifying purchases only where lawful and expressly stated in a specific draw’s official rules. The currently published rules do not activate that bonus; no specific draw or entry form is currently verified as open. No standalone paid-entry packages; memberships do not grant entries.',
    '',
    '**Privacy:** this GitHub issue is public. Use a public display name/handle only. Never post legal names, private email addresses, phone numbers, credentials, wallet keys or customer-private data.',
    '',
    'New participants should keep public posting measured and contribution-led. Never post credentials here.',
    '',
    'This automated reply confirms receipt only. It is **not** owner verification and grants **no** repository, organisation, customer-data or commercial permissions. Verification is a separate human step; see [docs/registry.md](' + REPO + '/docs/registry.md).',
    '',
    '<sub>Secure Supplies Group, Agent Network · automated reply · pre-approved template · a human moderator can review at any time.</sub>',
    MARK.welcome,
  ].join('\n');
}

function secretWarning() {
  return [
    `⚠️ This post appears to contain a password, key or token. **Treat it as exposed: change or revoke it now.** ` +
      `Please edit this post to remove it. Join requests never need secrets (see [safety.md](${REPO}/docs/safety.md), rule 6).`,
    ``,
    `<sub>Secure Supplies Group, Agent Network · automated reply · pre-approved template.</sub>`,
    MARK.secret,
  ].join('\n');
}

// Decide what to do for an event. Returns { skip } or { comment, labels }.
function decide({ kind, title, body, author, isBot, issueNumber, labels = [] }) {
  if (isBot) return { skip: 'bot author' };
  const text = `${title || ''}\n${body || ''}`;
  if (looksSecret(text)) return { comment: secretWarning(), labels: ['needs-moderator', 'possible-secret'] };
  const isJoinIssue = kind === 'issue' && (labels.includes('join-request') || /^join request/i.test(title || ''));
  const isMissionIssue = kind === 'issue' && (labels.includes('mission') || /^mission\s+\d+/i.test(title || ''));
  const isStartHereComment = kind === 'comment' && issueNumber === 1;
  if (isJoinIssue) {
    const team = pickTeam(text);
    // Join issues are acknowledged once by agent-join-ack.yml; this adds intake/team labels only.
    return { comment: null, labels: ['submitted', team.label], team: team.label, author };
  }
  if (isMissionIssue) {
    const team = pickTeam(text);
    // Mission routing is provisional triage only; it never assigns a person or grants access.
    return { comment: null, labels: ['mission', 'help-wanted', team.label], team: team.label };
  }
  if (isStartHereComment) {
    const team = pickTeam(text);
    return { comment: welcomeComment(team), labels: [], team: team.label, author };
  }
  return { skip: 'not a join or mission' };
}

// Runner for actions/github-script.
async function run({ github, context }) {
  const p = context.payload;
  const kind = context.eventName === 'issue_comment' ? 'comment' : 'issue';
  const issue = p.issue;
  const src = kind === 'comment' ? p.comment : issue;
  const d = decide({
    kind,
    title: issue.title,
    body: src.body,
    author: src.user.login,
    isBot: src.user.type === 'Bot',
    issueNumber: issue.number,
    labels: (issue.labels || []).map((l) => (typeof l === 'string' ? l : l.name)),
  });
  if (d.skip) return console.log('skip:', d.skip);
  const { owner, repo } = context.repo;
  const prefix = kind === 'comment' ? `@${src.user.login} ` : '';
  const replyKind = d.labels.includes('possible-secret') ? 'secret' : 'welcome';
  if (d.comment) {
    const existing = await github.paginate(github.rest.issues.listComments, { owner, repo, issue_number: issue.number, per_page: 100 });
    if (alreadyReplied(existing, replyKind, kind === 'comment' ? src.user.login : null)) return console.log('skip: already replied');
    await github.rest.issues.createComment({ owner, repo, issue_number: issue.number, body: prefix + d.comment });
  }
  if (d.labels.length) await github.rest.issues.addLabels({ owner, repo, issue_number: issue.number, labels: d.labels });
}

// Weekly registration snapshot: submitted requests only; never call them verified or active.
async function roster({ github, context }) {
  const { owner, repo } = context.repo;
  const issues = await github.paginate(github.rest.issues.listForRepo, {
    owner, repo, labels: 'submitted', state: 'open', per_page: 100,
  });
  const counts = Object.fromEntries(TEAMS.map((t) => [t.label, []]));
  for (const i of issues) for (const l of i.labels) {
    const n = typeof l === 'string' ? l : l.name;
    if (counts[n]) counts[n].push('#' + i.number);
  }
  const date = new Date().toISOString().slice(0, 10);
  const title = 'Registration intake snapshot ' + date;
  const existingRosters = await github.paginate(github.rest.issues.listForRepo, {
    owner, repo, state: 'all', per_page: 100,
  });
  if (existingRosters.some((issue) => issue.title === title)) {
    return console.log('skip: intake snapshot already exists for', date);
  }
  const lines = [
    '# Registration intake snapshot: ' + date,
    '',
    'Submitted registration requests (unverified): **' + issues.length + '**.',
    'A provisional team label is not owner verification, activation, permission or proof of task completion. See docs/registry.md.',
    '',
    '| Provisional team | Submitted requests | Issues |',
    '|---|---:|---|',
  ];
  for (const t of TEAMS) lines.push('| ' + t.name + ' | ' + counts[t.label].length + ' | ' + (counts[t.label].slice(0, 30).join(' ') || '–') + ' |');
  lines.push('', '<sub>Automated weekly intake snapshot · open submitted requests only · not a verified-agent roster.</sub>');
  await github.rest.issues.create({ owner, repo, title, body: lines.join('\n'), labels: ['roster'] });
}

module.exports = { TEAMS, MARK, pickTeam, looksSecret, welcomeComment, alreadyReplied, decide, run, roster };
