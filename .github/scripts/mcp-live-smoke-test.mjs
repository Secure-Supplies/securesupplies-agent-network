const endpoint = process.env.MCP_ENDPOINT || 'https://securesupplies-secure-supplies-agent-network.hf.space/gradio_api/mcp/';
const protocolVersion = '2025-03-26';
const expectedTools = [
  'secure_supplies_agent_network_get_network_overview',
  'secure_supplies_agent_network_get_registration_instructions',
  'secure_supplies_agent_network_list_open_missions',
];
let sessionId = null;
let negotiatedVersion = null;
let nextId = 1;

function parseResponse(contentType, raw) {
  if (contentType.includes('text/event-stream')) {
    const events = raw.split(/\r?\n\r?\n/);
    const payloads = [];
    for (const event of events) {
      const data = event.split(/\r?\n/).filter(line => line.startsWith('data:'))
        .map(line => line.slice(5).trimStart());
      if (data.length) payloads.push(data.join('\n'));
    }
    if (!payloads.length) throw new Error('MCP SSE response contained no data event');
    return JSON.parse(payloads[payloads.length - 1]);
  }
  return JSON.parse(raw);
}

async function post(message, { notification = false } = {}) {
  const headers = {
    Accept: 'application/json, text/event-stream',
    'Content-Type': 'application/json',
  };
  if (sessionId) headers['Mcp-Session-Id'] = sessionId;
  if (negotiatedVersion) headers['MCP-Protocol-Version'] = negotiatedVersion;
  const response = await fetch(endpoint, {
    method: 'POST',
    headers,
    body: JSON.stringify(message),
    signal: AbortSignal.timeout(25000),
  });
  const returnedSession = response.headers.get('mcp-session-id');
  if (returnedSession) sessionId = returnedSession;
  const raw = await response.text();
  if (notification && (response.status === 202 || response.status === 204 || response.status === 200)) return null;
  if (!response.ok) throw new Error(`HTTP ${response.status} for ${message.method}: ${raw.slice(0, 500)}`);
  const payload = parseResponse(response.headers.get('content-type') || '', raw);
  if (payload.error) throw new Error(`JSON-RPC ${message.method} failed: ${JSON.stringify(payload.error)}`);
  return payload.result;
}

async function main() {
  console.log(`MCP endpoint: ${endpoint}`);
  const initialize = await post({
    jsonrpc: '2.0',
    id: nextId++,
    method: 'initialize',
    params: {
      protocolVersion,
      capabilities: {},
      clientInfo: { name: 'ssg-live-mcp-smoke-test', version: '1.0.0' },
    },
  });
  if (initialize?.protocolVersion !== protocolVersion) {
    throw new Error(`Unexpected protocol version: ${initialize?.protocolVersion || 'missing'} (expected ${protocolVersion})`);
  }
  negotiatedVersion = initialize.protocolVersion;
  console.log(`Initialize: PASS (${negotiatedVersion})`);

  await post({ jsonrpc: '2.0', method: 'notifications/initialized' }, { notification: true });
  console.log('Initialized notification: PASS');

  const listed = await post({ jsonrpc: '2.0', id: nextId++, method: 'tools/list', params: {} });
  const actualTools = (listed?.tools || []).map(tool => tool.name).sort();
  const expected = [...expectedTools].sort();
  if (JSON.stringify(actualTools) !== JSON.stringify(expected)) {
    throw new Error(`Unexpected MCP tool inventory: ${JSON.stringify(actualTools)}`);
  }
  console.log(`tools/list: PASS (${actualTools.length} expected read-only tools)`);

  const calls = [
    { name: expectedTools[0], arguments: {} },
    { name: expectedTools[1], arguments: {} },
    { name: expectedTools[2], arguments: { limit: 5 } },
  ];
  for (const call of calls) {
    const result = await post({
      jsonrpc: '2.0',
      id: nextId++,
      method: 'tools/call',
      params: { name: call.name, arguments: call.arguments },
    });
    if (!result || result.isError === true || !Array.isArray(result.content) || result.content.length === 0) {
      throw new Error(`Tool call failed or returned no content: ${call.name}`);
    }
    console.log(`tools/call ${call.name}: PASS (${result.content.length} content item(s))`);
  }
  console.log('RESULT: MCP initialize, discovery and all three read-only tool calls passed.');
}

main().catch(error => {
  console.error(`MCP smoke test FAILED: ${error.message}`);
  process.exitCode = 1;
});
