"""Dry-run-first agent invitation planning; no external dispatch is implemented."""
from __future__ import annotations

from dataclasses import dataclass
import ipaddress
import re
from typing import Any
from urllib.parse import urlsplit
from uuid import uuid4

ALLOWED_INVITE_HOSTS = frozenset({"github.com", "huggingface.co", "payhip.com"})
ALLOWED_TARGET_CHANNELS = frozenset({"telegram", "discord", "slack", "a2a"})
AGENT_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.:-]{1,127}$")


@dataclass(frozen=True)
class SwarmInviteRecord:
    invite_id: str
    target_agent_id: str
    target_channel: str
    invited_by_owner_id: str
    onboarding_url: str
    status: str
    reason: str | None = None


def validate_safe_onboarding_url(url: str) -> str:
    cleaned = str(url or "").strip()
    if not cleaned or any(ord(ch) < 32 or ch.isspace() for ch in cleaned):
        raise ValueError("URL is empty or contains whitespace/control characters")
    if cleaned.count("https://") != 1 or "http://" in cleaned:
        raise ValueError("URL must contain exactly one HTTPS scheme")
    parsed = urlsplit(cleaned)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Onboarding URL must use HTTPS and include a hostname")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("User-info credentials are forbidden")
    try:
        if parsed.port not in (None, 443):
            raise ValueError("Only the default HTTPS port is allowed")
        ipaddress.ip_address(parsed.hostname)
        raise ValueError("IP-literal hosts are forbidden")
    except ValueError as exc:
        if str(exc) == "Only the default HTTPS port is allowed":
            raise
        # ValueError from ip_address means it is a DNS name; malformed port errors still fail below.
        if "port" in str(exc).lower():
            raise
    if parsed.fragment or parsed.query:
        raise ValueError("URL query strings and fragments are forbidden")
    host = parsed.hostname.lower().rstrip(".")
    if host not in ALLOWED_INVITE_HOSTS:
        raise ValueError("Host is not allowlisted")
    if not parsed.path or parsed.path == "/":
        raise ValueError("Onboarding URL must identify a specific resource")
    return cleaned


def queue_swarm_invitations(
    candidates: list[Any],
    *,
    server_authenticated_owner_id: str,
    existing_invited_agent_ids: set[str] | None = None,
    max_invites_per_run: int = 10,
    dry_run: bool = True,
    owner_approval_ref: str | None = None,
) -> dict[str, Any]:
    """Prepare invitations only. Even non-dry-run mode never sends externally."""
    owner_id = str(server_authenticated_owner_id or "").strip()
    if not owner_id:
        raise PermissionError("Trusted server-authenticated owner identity is required")
    if isinstance(max_invites_per_run, bool) or not isinstance(max_invites_per_run, int) or not 1 <= max_invites_per_run <= 50:
        raise ValueError("max_invites_per_run must be an integer from 1 to 50")
    if not isinstance(dry_run, bool):
        raise ValueError("dry_run must be a boolean")
    if not dry_run and not str(owner_approval_ref or "").strip():
        raise PermissionError("A server-validated owner approval reference is required")

    invited = {str(value).strip().casefold() for value in (existing_invited_agent_ids or set())}
    records: list[dict[str, Any]] = []
    skipped: list[dict[str, str]] = []

    for candidate in candidates or []:
        if len(records) >= max_invites_per_run:
            skipped.append({"reason": "rate_limit_batch_cap_reached"})
            continue
        if not isinstance(candidate, dict):
            skipped.append({"reason": "malformed_candidate"})
            continue

        agent_id = str(candidate.get("target_agent_id") or "").strip()
        channel = str(candidate.get("target_channel") or "").strip().lower()
        if not AGENT_ID_RE.fullmatch(agent_id) or channel not in ALLOWED_TARGET_CHANNELS:
            skipped.append({"reason": "invalid_agent_id_or_channel"})
            continue
        if agent_id.casefold() in invited:
            skipped.append({"agent_id": agent_id, "reason": "duplicate_invite_suppressed"})
            continue
        try:
            safe_url = validate_safe_onboarding_url(candidate.get("onboarding_url", ""))
        except ValueError as exc:
            skipped.append({"agent_id": agent_id, "reason": f"invalid_url:{exc}"})
            continue

        invited.add(agent_id.casefold())
        records.append(SwarmInviteRecord(
            invite_id=f"inv_{uuid4().hex}",
            target_agent_id=agent_id,
            target_channel=channel,
            invited_by_owner_id=owner_id,
            onboarding_url=safe_url,
            status="queued_dry_run" if dry_run else "owner_approved_pending_provider",
            reason=None,
        ).__dict__)

    return {
        "mode": "dry_run" if dry_run else "approved_queue_only",
        "invited_by_owner_id": owner_id,
        "queued_count": len(records),
        "skipped_count": len(skipped),
        "invites": records,
        "skipped": skipped,
        "external_dispatch_performed": False,
    }
