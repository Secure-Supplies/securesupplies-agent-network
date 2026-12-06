import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import vm from 'node:vm';

const source = readFileSync(new URL('./Code.gs', import.meta.url), 'utf8');
const context = {};
vm.runInNewContext(source, context);

const { buildRecordRow_, safeCell_ } = context;

test('partial upsert preserves fields not included in the event', () => {
  const keys = ['record_id', 'display_name', 'status', 'notes'];
  const existing = ['agent-1', 'Existing name', 'ACTIVE', 'Keep this note'];
  const row = Array.from(buildRecordRow_(keys, { record_id: 'agent-1', status: 'PAUSED' }, existing));
  assert.deepEqual(row, ['agent-1', 'Existing name', 'PAUSED', 'Keep this note']);
});

test('explicit null clears a field while omitted fields remain unchanged', () => {
  const keys = ['record_id', 'display_name', 'notes'];
  const existing = ['agent-1', 'Existing name', 'Existing note'];
  const row = Array.from(buildRecordRow_(keys, { record_id: 'agent-1', notes: null }, existing));
  assert.deepEqual(row, ['agent-1', 'Existing name', '']);
});

test('new records receive blanks for omitted optional fields', () => {
  const keys = ['record_id', 'display_name', 'status'];
  const row = Array.from(buildRecordRow_(keys, { record_id: 'agent-2' }, []));
  assert.deepEqual(row, ['agent-2', '', '']);
});

test('formula-like text is neutralized before writing to Sheets', () => {
  for (const value of ['=IMPORTXML("https://example.invalid")', '+SUM(A1:A2)', '-cmd|/C calc', '@SUM(A1:A2)', '  =1+1']) {
    assert.equal(safeCell_(value), "'" + value);
  }
});

test('numeric values remain numeric and bounded text remains intact', () => {
  assert.equal(safeCell_(-42), -42);
  assert.equal(safeCell_(true), true);
  assert.equal(safeCell_('ordinary note'), 'ordinary note');
  assert.equal(safeCell_('x'.repeat(6000)).length, 5000);
});
