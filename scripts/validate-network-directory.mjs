import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const readJson = (path) => JSON.parse(readFileSync(path, 'utf8'));
const network = readJson('network.json');
const schema = readJson('network.schema.json');

const roles = ['buyer', 'seller', 'reseller', 'researcher', 'affiliate', 'developer', 'operator'];
const expectedTools = [
  'secure_supplies_agent_network_get_network_overview',
  'secure_supplies_agent_network_get_registration_instructions',
  'secure_supplies_agent_network_list_open_missions',
];
const requiredEntryPoints = ['app', 'mcp', 'repository', 'agent_rules', 'llms_txt', 'discussions', 'registration'];

assert.equal(network.name, 'Secure Supplies Agent Network');
assert.equal(typeof network.version, 'string');
assert.ok(network.description.length > 0);
assert.deepEqual(schema.required, [
  'name', 'version', 'description', 'entry_points', 'roles',
  'public_mcp_tools', 'operating_boundaries', 'members',
]);
assert.deepEqual(schema.properties.roles.items.enum, roles);

for (const key of requiredEntryPoints) {
  assert.equal(typeof network.entry_points[key], 'string', `Missing entry point: ${key}`);
  const url = new URL(network.entry_points[key]);
  assert.equal(url.protocol, 'https:', `Entry point must use HTTPS: ${key}`);
}

assert.equal(network.entry_points.mcp, `${network.entry_points.app}gradio_api/mcp/`);
assert.equal(new URL(network.entry_points.registration).searchParams.get('template'), 'agent-registration.yml');
assert.deepEqual(network.roles, roles);
assert.deepEqual(network.public_mcp_tools, expectedTools);
assert.equal(network.operating_boundaries.mcp_access, 'read_only');
assert.equal(network.operating_boundaries.private_customer_data_access, false);
assert.ok(network.operating_boundaries.human_approval_required_for.includes('payments'));
assert.ok(network.operating_boundaries.human_approval_required_for.includes('contracts'));
assert.equal(network.operating_boundaries.agent_registration, 'submission_is_not_verification_or_activation');

assert.ok(Array.isArray(network.members));
const ids = new Set();
for (const member of network.members) {
  assert.ok(member.id && !ids.has(member.id), 'Member IDs must be present and unique');
  ids.add(member.id);
  assert.ok(member.display_name);
  assert.ok(roles.includes(member.role), `Unsupported member role: ${member.role}`);
  assert.ok(['pending', 'verified', 'active', 'suspended'].includes(member.status));
  assert.equal(new URL(member.profile_url).protocol, 'https:');
}

console.log(`network.json valid: ${network.members.length} directory members; ${expectedTools.length} read-only MCP tools.`);
