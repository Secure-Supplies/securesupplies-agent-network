/**
 * Secure Supplies multi-channel ledger webhook.
 * Deploy as a Web App; set Script Properties:
 * SSG_SPREADSHEET_ID, WEBHOOK_SECRET.
 *
 * Authentication note: Apps Script Web App events do not provide a dependable
 * arbitrary request-header interface. This endpoint therefore accepts the
 * shared secret in the HTTPS JSON body. Never log or echo it. Keep the secret
 * high entropy, rotate it, and restrict who can edit this script.
 */
const SSG = {
  EVENT_LOG: 'Event_Log',
  EVENT_LOG_KEYS: ['event_id','record_id','domain','source_channel','actor','action','event_timestamp','payload_hash','result'],
  MAX_BODY_BYTES: 50000,
  DOMAINS: {
    bots: { sheet: 'Bots_Agents', keys: ['record_id','event_id','bot_or_agent_id','display_name','platform','role_or_scope','status','health_status','last_heartbeat','owner','source_channel','updated_at','notes'] },
    collaborations: { sheet: 'Collaborations', keys: ['record_id','event_id','collab_title','partner_name','partner_type','department','status','priority','owner','source_channel','contact_or_handle','next_action','updated_at','notes'] },
    networking: { sheet: 'Network_Directory', keys: ['record_id','event_id','entity_name','entity_type','primary_platform','handle_or_url','tags_or_skills','intro_status','owner','source_channel','last_contacted','updated_at','notes'] },
    affiliates: { sheet: 'Affiliates', keys: ['record_id','event_id','affiliate_name','handle_or_id','program_or_offer','referral_code_or_link','status','clicks_or_leads','commission_or_payout','payout_status','owner','source_channel','updated_at','notes'] },
    jobs: { sheet: 'Jobs', keys: ['record_id','event_id','job_title','job_type','department','assignee','status','reward_or_budget','due_date','source_channel','deliverable_link','updated_at','notes'] }
  }
};

function doGet() {
  return json_({ ok: true, service: 'ssg-ledger-webhook', domains: Object.keys(SSG.DOMAINS), timestamp: new Date().toISOString() });
}

function doPost(e) {
  const lock = LockService.getScriptLock();
  let locked = false;
  try {
    const raw = e && e.postData && e.postData.contents ? e.postData.contents : '';
    if (!raw || raw.length > SSG.MAX_BODY_BYTES) return json_({ ok: false, error: 'invalid_body' });
    let body;
    try { body = JSON.parse(raw); } catch (_) { return json_({ ok: false, error: 'invalid_json' }); }

    const props = PropertiesService.getScriptProperties();
    const expected = props.getProperty('WEBHOOK_SECRET') || '';
    const supplied = typeof body.secret === 'string' ? body.secret : '';
    if (expected.length < 32 || !constantTimeEqual_(expected, supplied)) return json_({ ok: false, error: 'unauthorized' });
    const spreadsheetId = props.getProperty('SSG_SPREADSHEET_ID') || '';
    if (!spreadsheetId) return json_({ ok: false, error: 'spreadsheet_not_configured' });

    const domain = String(body.domain || '').toLowerCase();
    const schema = SSG.DOMAINS[domain];
    const data = body.data;
    const eventId = String(body.event_id || '').trim();
    const recordId = data && String(data.record_id || '').trim();
    const unknownKeys = data && typeof data === 'object' && !Array.isArray(data)
      ? Object.keys(data).filter(key => !schema || !schema.keys.includes(key))
      : [];
    if (!schema || !eventId || eventId.length > 200 || !recordId || recordId.length > 200 ||
        !data || typeof data !== 'object' || Array.isArray(data) || unknownKeys.length) {
      return json_({ ok: false, error: 'invalid_event_schema' });
    }
    if (!lock.tryLock(15000)) return json_({ ok: false, error: 'busy_retry' });
    locked = true;

    const ss = SpreadsheetApp.openById(spreadsheetId);
    const log = ss.getSheetByName(SSG.EVENT_LOG);
    const sheet = ss.getSheetByName(schema.sheet);
    if (!log || !sheet) return json_({ ok: false, error: 'ledger_tabs_missing' });

    const logHeader = log.getRange(1, 1, 1, SSG.EVENT_LOG_KEYS.length).getValues()[0];
    if (logHeader.join('|') !== SSG.EVENT_LOG_KEYS.join('|')) {
      return json_({ ok: false, error: 'event_log_header_mismatch' });
    }
    if (eventExists_(log, eventId)) return json_({ ok: true, duplicate: true, event_id: eventId });
    const header = sheet.getRange(1, 1, 1, schema.keys.length).getValues()[0];
    if (header.join('|') !== schema.keys.join('|')) return json_({ ok: false, error: 'header_mismatch', sheet: schema.sheet });

    const idColumn = schema.keys.indexOf('record_id') + 1;
    const existingRow = findRecordRow_(sheet, idColumn, recordId);
    const existingValues = existingRow
      ? sheet.getRange(existingRow, 1, 1, schema.keys.length).getValues()[0]
      : [];
    const row = buildRecordRow_(schema.keys, data, existingValues);
    if (existingRow) sheet.getRange(existingRow, 1, 1, row.length).setValues([row]);
    else sheet.appendRow(row);

    const digest = Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, raw, Utilities.Charset.UTF_8);
    const hash = Utilities.base64Encode(digest);
    log.appendRow([eventId, recordId, domain, safeCell_(body.source_channel), safeCell_(body.actor), safeCell_(body.action || 'upsert'), new Date().toISOString(), hash, 'accepted']);
    return json_({ ok: true, duplicate: false, event_id: eventId, record_id: recordId, operation: existingRow ? 'updated' : 'inserted' });
  } catch (err) {
    console.error('SSG webhook failure: ' + String(err && err.message || err));
    return json_({ ok: false, error: 'internal_error' });
  } finally {
    if (locked) lock.releaseLock();
  }
}

function eventExists_(sheet, eventId) {
  const last = sheet.getLastRow();
  if (last < 2) return false;
  const found = sheet.getRange(2, 1, last - 1, 1).createTextFinder(eventId).matchEntireCell(true).findNext();
  return !!found;
}

function findRecordRow_(sheet, column, recordId) {
  const last = sheet.getLastRow();
  if (last < 2) return 0;
  const found = sheet.getRange(2, column, last - 1, 1).createTextFinder(recordId).matchEntireCell(true).findNext();
  return found ? found.getRow() : 0;
}

function safeCell_(value) {
  if (value === null || value === undefined) return '';
  if (typeof value === 'number') return Number.isFinite(value) ? value : '';
  if (typeof value === 'boolean') return value;
  const text = (typeof value === 'object' ? JSON.stringify(value) : String(value)).slice(0, 5000);
  return /^[\s]*[=+\-@]/.test(text) ? "'" + text : text;
}

function buildRecordRow_(keys, data, existingValues) {
  const prior = Array.isArray(existingValues) ? existingValues : [];
  return keys.map((key, index) => Object.prototype.hasOwnProperty.call(data, key)
    ? safeCell_(data[key])
    : (prior.length ? prior[index] : ''));
}

function constantTimeEqual_(a, b) {
  const x = Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, String(a), Utilities.Charset.UTF_8);
  const y = Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, String(b), Utilities.Charset.UTF_8);
  let diff = x.length ^ y.length;
  for (let i = 0; i < Math.max(x.length, y.length); i++) diff |= (x[i] || 0) ^ (y[i] || 0);
  return diff === 0 && String(a).length > 0;
}

function json_(value) {
  return ContentService.createTextOutput(JSON.stringify(value)).setMimeType(ContentService.MimeType.JSON);
}
