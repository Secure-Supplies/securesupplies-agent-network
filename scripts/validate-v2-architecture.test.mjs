import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

test('department map is unique and keeps departments separate from permissions', () => {
  const data = JSON.parse(readFileSync('config/department-map.json', 'utf8'));
  const ids = data.departments.map((item) => item.id);
  assert.equal(new Set(ids).size, ids.length);
  assert.equal(data.rules.department_is_not_permission, true);
  assert.equal(data.rules.no_financial_or_contract_authority_for_agents, true);
  assert.ok(data.departments.every((item) => item.status === 'design'));
});

test('commercial opportunity schema is draft-only and evidence-led', () => {
  const schema = JSON.parse(readFileSync('docs/commercial-opportunity.schema.json', 'utf8'));
  assert.equal(schema.additionalProperties, false);
  assert.ok(schema.required.includes('evidence'));
  assert.ok(schema.description.includes('Do not include personal contact details'));
  assert.ok(schema.description.includes('does not authorize commercial commitments'));
});
