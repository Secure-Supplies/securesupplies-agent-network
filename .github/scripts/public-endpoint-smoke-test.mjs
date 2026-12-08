const targets = [
  {
    name: 'Secure Supplies main website',
    url: 'https://securesupplies.us/',
  },
  {
    name: 'Agent Network GitHub Pages',
    url: 'https://secure-supplies.github.io/securesupplies-agent-network/',
  },
  {
    name: 'Creator Network GitHub Pages demo',
    url: 'https://secure-supplies.github.io/secure-supplies-creator-network/',
  },
  {
    name: 'Hugging Face Agent Network Space',
    url: 'https://huggingface.co/spaces/securesupplies/secure-supplies-agent-network',
  },
  {
    name: 'Hugging Face Agent Network app',
    url: 'https://securesupplies-secure-supplies-agent-network.hf.space/',
  },
];

async function check(target) {
  const response = await fetch(target.url, {
    method: 'GET',
    redirect: 'follow',
    headers: {
      'User-Agent': 'Secure-Supplies-Network-HealthCheck/1.0',
      Accept: 'text/html,application/xhtml+xml,*/*',
    },
    signal: AbortSignal.timeout(20000),
  });

  if (!response.ok) {
    const body = (await response.text()).slice(0, 240);
    throw new Error(
      `${target.name}: HTTP ${response.status} at ${response.url}; body: ${body}`,
    );
  }

  const body = await response.text();
  if (!body.trim()) {
    throw new Error(`${target.name}: HTTP ${response.status} returned an empty body`);
  }

  console.log(
    `PASS ${target.name}: HTTP ${response.status}; final URL ${response.url}; ${body.length} bytes`,
  );
}

async function main() {
  const failures = [];
  for (const target of targets) {
    try {
      await check(target);
    } catch (error) {
      failures.push(error.message);
      console.error(`FAIL ${target.name}: ${error.message}`);
    }
  }

  if (failures.length) {
    throw new Error(`${failures.length} public endpoint check(s) failed`);
  }

  console.log(`PASS all ${targets.length} public network endpoints`);
}

main().catch((error) => {
  console.error(`Public endpoint smoke test FAILED: ${error.message}`);
  process.exitCode = 1;
});
