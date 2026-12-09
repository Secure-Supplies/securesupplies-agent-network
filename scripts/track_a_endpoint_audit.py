from __future__ import annotations

import argparse
import http.client
import ipaddress
import json
import re
import socket
import ssl
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, Optional, Sequence
from urllib.parse import urljoin, urlsplit, urlunsplit

DEFAULT_ALLOWED_HOSTS = frozenset({
    "huggingface.co", "github.com", "securesupplies.us", "www.securesupplies.us",
    "payhip.com", "gumroad.com", "patreon.com", "www.patreon.com",
})

DEFAULT_TRACK_A_TARGETS = [
    {"id": "hf-mcp-space", "channel": "mcp_space", "url": "https://huggingface.co/spaces/securesupplies/secure-supplies-agent-network", "expected_path_prefix": "/spaces/securesupplies/secure-supplies-agent-network"},
    {"id": "gh-agent-network", "channel": "github_repo", "url": "https://github.com/Secure-Supplies/securesupplies-agent-network", "expected_path_prefix": "/Secure-Supplies/securesupplies-agent-network"},
    {"id": "gh-creator-network", "channel": "github_repo", "url": "https://github.com/SecureSupplies/secure-supplies-creator-network", "expected_path_prefix": "/SecureSupplies/secure-supplies-creator-network"},
    {"id": "site-main", "channel": "web_site", "url": "https://securesupplies.us/", "expected_path_prefix": "/"},
    {"id": "site-giveaways", "channel": "web_funnel", "url": "https://securesupplies.us/giveaways/", "expected_path_prefix": "/giveaways"},
    {"id": "payhip-store", "channel": "creator_funnel", "url": "https://payhip.com/SecureSupply", "expected_path_prefix": "/SecureSupply"},
    {"id": "gumroad-store", "channel": "creator_funnel", "url": "https://gumroad.com/", "expected_path_prefix": "/"},
    {"id": "patreon-membership", "channel": "creator_funnel", "url": "https://www.patreon.com/c/securesupplies", "expected_path_prefix": "/c/securesupplies"},
]

SECRET_PATTERNS = (
    re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bhf_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    re.compile(r"\bBearer\s+[A-Za-z0-9._~+/-]{16,}={0,2}\b", re.IGNORECASE),
    re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
)
TEXT_SUFFIXES = {".py", ".md", ".txt", ".json", ".yaml", ".yml", ".toml", ".ini", ".cfg", ".sh", ".gs", ".js", ".ts", ".tsx", ".jsx", ".html", ".xml", ".sql", ".env"}
TEXT_FILENAMES = {".env", ".env.example", "Dockerfile", "Makefile"}
MAX_SCAN_BYTES = 1_048_576
REDIRECT_CODES = {301, 302, 303, 307, 308}


class AuditInputError(ValueError):
    pass


@dataclass(frozen=True)
class AuditFinding:
    target_id: str
    channel: str
    url: str
    host_allowed: bool
    scheme_ok: bool
    path_matches: bool
    secret_leak_detected: bool
    http_status: Optional[int]
    final_url: Optional[str]
    reachable_and_aligned: Optional[bool]
    note: str


def scan_text_for_secrets(content: str) -> bool:
    return any(pattern.search(content) for pattern in SECRET_PATTERNS)


def scan_files_for_secrets(paths: Iterable[Path], max_bytes: int = MAX_SCAN_BYTES) -> list[str]:
    flagged: list[str] = []
    for root in paths:
        root = Path(root)
        if not root.exists():
            continue
        candidates = [root] if root.is_file() else root.rglob("*")
        for path in candidates:
            if not path.is_file() or path.is_symlink() or ".git" in path.parts:
                continue
            if path.name not in TEXT_FILENAMES and path.suffix.lower() not in TEXT_SUFFIXES:
                continue
            try:
                if path.stat().st_size > max_bytes:
                    continue
                raw = path.read_bytes()
                if b"\x00" in raw:
                    continue
                content = raw.decode("utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            if scan_text_for_secrets(content):
                flagged.append(str(path))
    return sorted(set(flagged))


def _path_aligned(actual_path: str, expected_prefix: str) -> bool:
    actual = actual_path or "/"
    prefix = expected_prefix or "/"
    if not prefix.startswith("/"):
        return False
    if prefix == "/":
        return actual.startswith("/")
    return actual == prefix.rstrip("/") or actual.startswith(prefix.rstrip("/") + "/")


def _validate_url(url: str, allowed_hosts: set[str], expected_prefix: str) -> tuple[bool, str, str]:
    try:
        parsed = urlsplit(url)
        host = (parsed.hostname or "").lower().rstrip(".")
        port = parsed.port
    except ValueError:
        return False, "", "Malformed URL or port"
    if parsed.scheme.lower() != "https":
        return False, host, "HTTPS is required"
    if not host or host not in allowed_hosts:
        return False, host, "Host is not allowlisted"
    if parsed.username is not None or parsed.password is not None:
        return False, host, "URL credentials are forbidden"
    if port not in (None, 443):
        return False, host, "Only the default HTTPS port is allowed"
    if parsed.fragment:
        return False, host, "URL fragments are not allowed"
    if not _path_aligned(parsed.path or "/", expected_prefix):
        return False, host, "Configured path does not match expected path prefix"
    return True, host, "URL format, host and path are aligned"


def _resolve_public_ip(host: str) -> str:
    answers = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    ips = sorted({answer[4][0] for answer in answers})
    if not ips:
        raise OSError("DNS returned no addresses")
    parsed_ips = [ipaddress.ip_address(ip) for ip in ips]
    if any(not ip.is_global for ip in parsed_ips):
        raise OSError("DNS resolved to a non-public, reserved, or special-use address")
    return ips[0]


def _pinned_head_request(host: str, ip: str, path_and_query: str, timeout: float) -> tuple[int, Optional[str]]:
    class PinnedHTTPSConnection(http.client.HTTPSConnection):
        def connect(self):
            raw = socket.create_connection((ip, 443), self.timeout, self.source_address)
            self.sock = self._context.wrap_socket(raw, server_hostname=host)

    connection = PinnedHTTPSConnection(host, timeout=timeout, context=ssl.create_default_context())
    try:
        connection.request("HEAD", path_and_query, headers={"Host": host, "User-Agent": "SecureSupplies-TrackA-Audit/2.1", "Connection": "close"})
        response = connection.getresponse()
        return int(response.status), response.getheader("Location")
    finally:
        connection.close()


def probe_canonical_url(url: str, *, allowed_hosts: set[str], expected_path_prefix: str, timeout_seconds: float = 8.0, max_hops: int = 4) -> tuple[Optional[int], Optional[str], bool, str]:
    current = url
    for hop in range(max_hops + 1):
        valid, host, reason = _validate_url(current, allowed_hosts, expected_path_prefix)
        if not valid:
            return None, current, False, f"Redirect rejected: {reason}"
        parsed = urlsplit(current)
        try:
            ip = _resolve_public_ip(host)
            path_query = urlunsplit(("", "", parsed.path or "/", parsed.query, ""))
            status, location = _pinned_head_request(host, ip, path_query, timeout_seconds)
        except (OSError, ssl.SSLError, http.client.HTTPException, TimeoutError) as exc:
            return None, current, False, f"Network probe failed: {type(exc).__name__}: {exc}"
        if status in REDIRECT_CODES:
            if not location:
                return status, current, False, f"HTTP {status} redirect missing Location"
            if hop >= max_hops:
                return status, current, False, "Redirect hop limit exceeded"
            current = urljoin(current, location)
            continue
        aligned = 200 <= status < 300 and _path_aligned(parsed.path or "/", expected_path_prefix)
        return status, current, aligned, f"HTTP {status}; final host and expected path validated" if aligned else f"HTTP {status}; final response not successful or path misaligned"
    return None, current, False, "Redirect hop limit exceeded"


def load_targets(path: Optional[Path]) -> list[dict[str, str]]:
    if path is None:
        return [dict(item) for item in DEFAULT_TRACK_A_TARGETS]
    loaded = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(loaded, list):
        raise AuditInputError("targets-file must contain a JSON array")
    result: list[dict[str, str]] = []
    for index, item in enumerate(loaded):
        if not isinstance(item, dict) or not isinstance(item.get("url"), str):
            raise AuditInputError(f"target at index {index} must be an object with a URL string")
        result.append({"id": str(item.get("id", f"custom-{index}")), "channel": str(item.get("channel", "custom")), "url": item["url"], "expected_path_prefix": str(item.get("expected_path_prefix", "/"))})
    return result


def audit_targets(targets: Sequence[dict[str, str]], *, allowed_hosts: Iterable[str] = DEFAULT_ALLOWED_HOSTS, probe: bool = False, timeout_seconds: float = 8.0) -> list[AuditFinding]:
    host_set = {str(host).strip().lower().rstrip(".") for host in allowed_hosts if str(host).strip()}
    findings: list[AuditFinding] = []
    for item in targets:
        target_id = str(item.get("id", "unknown"))
        channel = str(item.get("channel", "unspecified"))
        url = str(item.get("url", ""))
        expected = str(item.get("expected_path_prefix", "/"))
        valid, host, reason = _validate_url(url, host_set, expected)
        secret = scan_text_for_secrets(url)
        if secret:
            valid = False
            reason = "Secret/token pattern detected in URL"
        if not valid:
            findings.append(AuditFinding(target_id, channel, url, host in host_set, url.lower().startswith("https://"), False, secret, None, None, False, f"Rejected: {reason}"))
            continue
        if not probe:
            findings.append(AuditFinding(target_id, channel, url, True, True, True, False, None, None, None, "Offline allowlist, path and URL-secret checks passed; reachability not tested"))
            continue
        status, final_url, aligned, note = probe_canonical_url(url, allowed_hosts=host_set, expected_path_prefix=expected, timeout_seconds=timeout_seconds)
        final_path_ok = bool(final_url) and _path_aligned(urlsplit(final_url).path or "/", expected)
        findings.append(AuditFinding(target_id, channel, url, True, True, final_path_ok, False, status, final_url, aligned, note))
    return findings


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Secure Supplies Track A endpoint and secret auditor")
    parser.add_argument("--targets-file", type=Path)
    parser.add_argument("--allow-host", action="append", default=[], help="Explicit additional exact hostname allowlist entry")
    parser.add_argument("--scan-path", action="append", default=[], help="Repository/config/prompt path; defaults to current directory")
    parser.add_argument("--probe", action="store_true", help="Opt in to HTTPS HEAD probes; offline checks are the default")
    parser.add_argument("--timeout", type=float, default=8.0)
    args = parser.parse_args(argv)
    if not 0.5 <= args.timeout <= 30:
        parser.error("--timeout must be between 0.5 and 30 seconds")
    allowed = set(DEFAULT_ALLOWED_HOSTS) | {host.strip().lower().rstrip(".") for host in args.allow_host if host.strip()}
    targets = load_targets(args.targets_file)
    scan_roots = args.scan_path or ["."]
    secret_hits = scan_files_for_secrets(Path(path) for path in scan_roots)
    findings = audit_targets(targets, allowed_hosts=allowed, probe=args.probe and not secret_hits, timeout_seconds=args.timeout)
    report = {
        "track": "Track A — endpoint, funnel and repository secret audit",
        "spend_usd": 0.0,
        "network_probe_requested": bool(args.probe),
        "network_probe_performed": bool(args.probe and not secret_hits),
        "secret_scan_hits": secret_hits,
        "global_verified_cycles": 0,
        "global_verified_cycles_status": "NOT_ESTABLISHED",
        "global_verified_conversions": "NOT_ESTABLISHED",
        "findings": [asdict(finding) for finding in findings],
    }
    print(json.dumps(report, indent=2))
    return 2 if secret_hits else (1 if any(f.reachable_and_aligned is False for f in findings) else 0)


if __name__ == "__main__":
    raise SystemExit(main())
