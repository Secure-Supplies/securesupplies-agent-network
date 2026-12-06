import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const readJson = (path) => JSON.parse(readFileSync(path, 'utf8'));
const departments = readJson('config/department-map.json');
const opportunitySchema = readJson('docs/commercial-opportunity.schema.json');

assert.equal(departments.version, '1.0.0');
assert.equal(departments.authority, 'PRIME_DIRECTIVES.md');
assert.equal(departments.operating_team_register, 'docs/TEAMS.md');
assert.equal(departments.rules.department_is_not_permission, true);
assert.equal(departments.rules.no_financial_or_contract_authority_for_agents, true);
assert.ok(Array.isArray(departments.departments));
assert.equal(departments.departments.length, 13, 'Expected 13 separated functional departments');
const ids = new Set();
for (const department of departments.departments) {
  assert.match(department.id, /^[a-z0-9-]+$/);
  assert.ok(!ids.has(department.id), `Duplicate department ID: ${department.id}`);
  ids.add(department.id);
  assert.ok(department.name.length > 2);
  assert.equal(department.status, 'design');
  assert.ok(Array.isArray(department.team_labels));
}
assert.equal(opportunitySchema.title, 'Secure Supplies public-safe commercial opportunity draft');
assert.equal(opportunitySchema.additionalProperties, false);
assert.ok(opportunitySchema.required.includes('opportunity_id'));
assert.ok(opportunitySchema.required.includes('evidence'));
assert.ok(opportunitySchema.properties.stage.enum.includes('RECONCILED'));
assert.ok(opportunitySchema.properties.direction.enum.includes('BUYER_DEMAND'));
assert.ok(opportunitySchema.properties.direction.enum.includes('SELLER_SUPPLY'));
assert.equal(opportunitySchema.allOf[0].then.required.includes('assigned_human_owner_ref'), true);
console.log(`V2 architecture valid: ${departments.departments.length} departments; opportunity schema valid.`);
