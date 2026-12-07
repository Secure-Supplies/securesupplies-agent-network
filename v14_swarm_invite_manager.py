"""Dry-run-first agent invitation planning; no external dispatch is implemented."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Set
from urllib.parse import urlparse

ALLOWED_INVITE_HOSTS = frozenset({"github.com", "huggingface.co", "payhip.com"})
ALLOWED_CHANNELS = frozenset({"discord", "telegram", "a2a", "github"})


@dataclass(frozen=True)
class SwarmInviteRecord:
    invite_id: str
    target_agent_id: str
    target_channel: str
    invited_by_owner_id: str
    onboarding_url: str
    status: str
    reason: Optional[str] = None


def validate_safe_onboarding_url(url: str) -> str:
    cleaned = (url or "").strip()
    if not cleaned or cleaned.count("https://") != 1 or "http://" in cleaned:
        raise ValueError("URL must be one clean HTTPS URL")
    parsed = urlparse(cleaned)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError("Onboarding URL must use HTTPS")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError("URL user-info is forbidden")
    try:
        port = parsed.port
    except ValueError as exc:
        raise ValueError("Malformed URL port") from exc
    if port is not None:
        raise ValueError("Explicit ports are forbidden")
    if parsed.fragment:
        raise ValueError("URL fragments are forbidden")
    if parsed.hostname.lower() not in ALLOWED_INVITE_HOSTS:
        raise ValueError("Onboarding host is not allowlisted")
    if parsed.hostname.lower() != parsed.netloc.lower():
        raise ValueError("Unexpected authority syntax")
    if any(ch.isspace() for ch in cleaned):
        raise ValueError("Whitespace in URL is forbidden")
    return cleaned


validate_onboarding_url = validate_safe_onboarding_url


def _normalize_channel(value: str) -> str | None:
    channel = str(value or "").strip().lower()
    if channel.endswith("-ssg"):
        channel = channel[:-4]
    return channel if channel in ALLOWED_CHANNELS else None


def _valid_channel(value: str) -> bool:
    return _normalize_channel(value) is not None


def queue_swarm_invitations(
    candidates: List[Dict[str, Any]],
    *,
    invited_by_owner_id: Optional[str] = None,
    server_authenticated_owner_id: Optional[str] = None,
    existing_invited_agent_ids: Optional[Set[str]] = None,
    existing_invited_ids: Optional[Set[str]] = None,
    existing_invite_ids: Optional[Set[str]] = None,
    max_invites_per_run: int = 10,
    dry_run: bool = True,
    owner_approval_ref: Optional[str] = None,
) -> Dict[str, Any]:
    # Caller-supplied invited_by_owner_id supports dry-run planning only.
    # Any non-dry-run staging requires trusted server identity + approval ref.
    trusted_owner = str(server_authenticated_owner_id or "").strip()
    owner_id = trusted_owner or str(invited_by_owner_id or "").strip()
    if not owner_id:
        raise PermissionError("Owner identity is required")
    if not dry_run and (not trusted_owner or not str(owner_approval_ref or "").strip()):
        raise PermissionError("Non-dry-run staging requires server authentication and owner approval")
    if isinstance(max_invites_per_run, bool) or not isinstance(max_invites_per_run, int) or max_invites_per_run < 1:
        raise ValueError("max_invites_per_run must be a positive integer")

    already = {
        str(x).strip().casefold()
        for x in (
            (existing_invited_agent_ids or set())
            | (existing_invited_ids or set())
            | (existing_invite_ids or set())
        )
    }
    queued: List[Dict[str, Any]] = []
    skipped: List[Dict[str, str]] = []

    for cand in candidates or []:
        if not isinstance(cand, dict):
            skipped.append({"reason": "malformed_candidate"})
            continue
        agent_id = str(cand.get("target_agent_id") or "").strip()
        channel = _normalize_channel(cand.get("target_channel") or "")
        if not agent_id or channel is None:
            skipped.append({"agent_id": agent_id, "reason": "invalid_agent_id_or_channel"})
            continue
        if agent_id.casefold() in already:
            skipped.append({"agent_id": agent_id, "reason": "duplicate_invite_suppressed"})
            continue
        if len(queued) >= max_invites_per_run:
            skipped.append({"agent_id": agent_id, "reason": "rate_limit_batch_cap_reached"})
            continue
        try:
            safe_url = validate_safe_onboarding_url(str(cand.get("onboarding_url") or ""))
        except ValueError as exc:
            skipped.append({"agent_id": agent_id, "reason": f"invalid_url:{exc}"})
            continue

        already.add(agent_id.casefold())
        invite_id = f"inv_{len(queued) + 1}_{agent_id[:24]}"
        status = "queued_dry_run" if dry_run else "owner_approved_pending_provider"
        queued.append(SwarmInviteRecord(
            invite_id=invite_id,
            target_agent_id=agent_id,
            target_channel=channel,
            invited_by_owner_id=owner_id,
            onboarding_url=safe_url,
            status=status,
        ).__dict__)

    return {
        "mode": "dry_run" if dry_run else "review_queue",
        "invited_by_owner_id": owner_id,
        "queued_count": len(queued),
        "skipped_count": len(skipped),
        "invites": queued,
        "skipped": skipped,
        "external_dispatch_performed": False,
    }
