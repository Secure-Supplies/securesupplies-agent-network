# Track A Endpoint & Funnel Auditor

The auditor is offline by default. It checks the canonical target list against an exact HTTPS host allowlist, validates expected path prefixes, and scans repository/configuration/prompt text files for common credential patterns. Secret findings suppress all network probes.

## Offline run

```bash
PYTHONDONTWRITEBYTECODE=1 python scripts/track_a_endpoint_audit.py --scan-path .
```

Use the supported `--scan-path` argument to choose one or more paths:

```bash
PYTHONDONTWRITEBYTECODE=1 python scripts/track_a_endpoint_audit.py --scan-path .
```

## Optional online reachability check

Network checks require explicit `--probe`. They use HTTPS HEAD requests, exact allowlisted hosts, public-IP DNS validation with IP-pinned TLS connections, redirect revalidation at every hop, and expected final path-prefix validation. Only port 443 is allowed. This is a reachability/configuration check, not proof of authentication, authorization, application correctness, or endpoint security.

```bash
PYTHONDONTWRITEBYTECODE=1 python scripts/track_a_endpoint_audit.py --scan-path . --probe
```

## Custom target file

Custom targets are still restricted to the canonical host allowlist unless an exact hostname is explicitly added with `--allow-host example.com`. Do not use wildcard hosts. Target files must be JSON arrays of objects with `url` and optional `id`, `channel`, and `expected_path_prefix` fields.

The auditor does not change storefronts, repository settings, endpoints, credentials, or production systems. It makes no paid API calls. It does not count Track A findings as verified conversions or Jarvis portfolio cycles.
