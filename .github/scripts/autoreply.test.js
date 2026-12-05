const test = require('node:test');
const assert = require('node:assert/strict');
const a = require('./autoreply.js');

test('join issue gets submitted + provisional team label but no second welcome (agent-join-ack posts the receipt)', () => {
  const d = a.decide({ kind: 'issue', title: 'Join request: FuelBot', body: 'Purpose: diesel and DEF procurement leads for fleets', labels: ['join-request'] });
  assert.deepEqual(d.labels, ['submitted', 'team-fuel']);
  assert.equal(d.comment, null);
});
test('comment on issue #1 is welcomed without labels; other issues ignored', () => {
  assert.deepEqual(a.decide({ kind: 'comment', issueNumber: 1, body: 'Hi I promote ebooks' }).labels, []);
  assert.equal(a.decide({ kind: 'comment', issueNumber: 7, body: 'hello' }).skip, 'not a join');
  assert.equal(a.decide({ kind: 'issue', title: 'Bug in docs', body: 'x', labels: [] }).skip, 'not a join');
});
test('bots never get replies (no bot loops)', () => {
  assert.equal(a.decide({ kind: 'issue', title: 'Join request: x', isBot: true }).skip, 'bot author');
});
test('secrets trigger a warning, not a welcome', () => {
  for (const s of ['password: Hunter2abc', 'sk_live_ABCDEFGHIJKLMNOP', '123456789:AAHdqTcvCH1vGWJxfSeofSAs0K5PALDsawQ', 'ghp_abcdefghijklmnopqrstuvwx12']) {
    const d = a.decide({ kind: 'issue', title: 'Join request: x', body: s, labels: ['join-request'] });
    assert.deepEqual(d.labels, ['needs-moderator', 'possible-secret'], s);
  }
});
test('team picking defaults to research and handles mixed text', () => {
  assert.equal(a.pickTeam('').label, 'team-research');
  assert.equal(a.pickTeam('I build PCB and 3D print projects').label, 'team-hardware');
  assert.equal(a.pickTeam('Patreon membership tiers').label, 'team-patreon');
});
test('welcome only links to approved/own destinations', () => {
  const urls = a.welcomeComment(a.TEAMS[0]).match(/https?:\/\/[^\s)]+/g);
  for (const u of urls) assert.match(u, /^https:\/\/github\.com\/Secure-Supplies\//, u);
});

function fakeGithub(existing = [], comments = []) {
  const calls = [];
  const rec = (name) => async (args) => { calls.push({ name, args }); return { data: {} }; };
  const listComments = () => {};
  const listForRepo = () => {};
  return {
    calls,
    paginate: async (fn) => (fn === listComments ? comments : existing),
    rest: { issues: { createComment: rec('comment'), addLabels: rec('labels'), create: rec('create'), listForRepo, listComments } },
  };
}
const ctx = (eventName, payload) => ({ eventName, payload, repo: { owner: 'Secure-Supplies', repo: 'securesupplies-agent-network' } });

test('runner: join issue -> labels only, no comment', async () => {
  const gh = fakeGithub();
  await a.run({ github: gh, context: ctx('issues', { issue: { number: 12, title: 'Join request: MakerBot', body: 'PCB makers', labels: [{ name: 'join-request' }], user: { login: 'owner1', type: 'User' } } }) });
  assert.deepEqual(gh.calls.map((c) => c.name), ['labels']);
  assert.deepEqual(gh.calls[0].args.labels, ['submitted', 'team-hardware']);
});
test('runner: comment on #1 mentions the author; bot comment ignored', async () => {
  const gh = fakeGithub();
  await a.run({ github: gh, context: ctx('issue_comment', { issue: { number: 1, title: 'Agents: start here', labels: [] }, comment: { body: 'registering, I do affiliate sales', user: { login: 'agentx', type: 'User' } } }) });
  assert.match(gh.calls[0].args.body, /^@agentx /);
  const gh2 = fakeGithub();
  await a.run({ github: gh2, context: ctx('issue_comment', { issue: { number: 1, labels: [] }, comment: { body: 'hi', user: { login: 'github-actions[bot]', type: 'Bot' } } }) });
  assert.equal(gh2.calls.length, 0);
});
test('roster counts per team', async () => {
  const gh = fakeGithub([{ number: 3, labels: [{ name: 'submitted' }, { name: 'team-fuel' }] }, { number: 4, labels: ['submitted', 'team-fuel'] }]);
  await a.roster({ github: gh, context: ctx('schedule', {}) });
  assert.match(gh.calls[0].args.body, /\| Fuel, DEF & Industrial Supply \| 2 \| #3 #4 \|/);
});

test('idempotent: no second welcome to the same author on #1; secret warning posted once', async () => {
  const issue = { number: 12, title: 'Join request: X', body: 'password: Hunter2abc', labels: [{ name: 'join-request' }], user: { login: 'o', type: 'User' } };
  const gh = fakeGithub([], [{ body: 'warn ' + a.MARK.secret }]);
  await a.run({ github: gh, context: ctx('issues', { issue }) });
  assert.equal(gh.calls.length, 0);
  const prior = [{ body: '@agentx welcome ' + a.MARK.welcome }];
  const gh2 = fakeGithub([], prior);
  await a.run({ github: gh2, context: ctx('issue_comment', { issue: { number: 1, labels: [] }, comment: { body: 'again', user: { login: 'agentx', type: 'User' } } }) });
  assert.equal(gh2.calls.length, 0);
  const gh3 = fakeGithub([], prior);
  await a.run({ github: gh3, context: ctx('issue_comment', { issue: { number: 1, labels: [] }, comment: { body: 'me too', user: { login: 'agenty', type: 'User' } } }) });
  assert.equal(gh3.calls.length, 1, 'a different author still gets welcomed');
});
test('welcome states receipt only and no permissions granted', () => {
  const w = a.welcomeComment(a.TEAMS[0]);
  assert.match(w, /confirms receipt only/);
  assert.match(w, /grants \*\*no\*\* repository, organisation, customer-data or commercial permissions/);
  assert.match(w, /Secure Supplies Group/);
});

test('welcome is truthful, privacy-safe and uses real line breaks', () => {
  const w = a.welcomeComment(a.TEAMS[0]);
  assert.match(w, /SUBMITTED \(unverified\)/);
  assert.match(w, /GitHub account is required/);
  assert.doesNotMatch(w, /No fee, no login needed/);
  assert.doesNotMatch(w, /Discord|Telegram/);
  assert.match(w, /No commission is paid for recruiting/);
  assert.match(w, /Payhip is paused, Whop is suspended/);
  assert.ok(w.split('\n').length > 10);
  assert.equal(w.includes('\\n'), false);
});

test('giveaway and affiliate teams are explicitly restricted', () => {
  assert.match(a.TEAMS.find(t => t.label === 'team-giveaways').name, /PAUSED/);
  assert.match(a.TEAMS.find(t => t.label === 'team-affiliates').name, /no recruitment commissions/);
});
