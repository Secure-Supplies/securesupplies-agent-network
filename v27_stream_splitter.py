"""Public-safe signal projection and restricted internal review routing.

This module is a pure transformation layer. It does not authenticate callers,
write to a database, advance lead states, or dispatch notifications.

IMPORTANT: server_authenticated_actor_id must come only from trusted server-side
authentication middleware. This argument is not itself an authentication mechanism.
Database RLS and the API boundary remain the security enforcement points.
"""
from __future__ import annotations

from datetime import datetime
import re
from typing import Any
from urllib.parse import urlsplit

ALLOWED_PUBLIC_PLATFORMS = frozenset(
    {"telegram", "discord", "slack", "moltbook", "github", "a2a"}
)
ALLOWED_SIGNAL_KINDS = frozenset(
    {"discussion", "referral_share", "published_research", "potential_opportunity", "collaboration"}
)
ALLOWED_PERMISSION_BASES = frozenset(
    {"first_party_opt_in", "user_provided", "licensed_provider", "public_business_source"}
)
WEAK_PROVENANCE_VALUES = frozenset(
    {"", "none", "unknown", "n/a", "tbd", "chat_mention_only", "rumor", "unverified", "unverified_rumor"}
)
EMAIL_RE = re.compile(r"^[A-Za-z0-9.!#$%&'*+/=?^`_{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$")
PHONE_RE = re.compile(r"^\+[1-9]\d{7,14}$")


def validated_public_platform(raw_platform: Any) -> str:
    value = str(raw_platform or "").strip().lower()
    return value if value in ALLOWED_PUBLIC_PLATFORMS else "other"


def validated_signal_kind(raw_kind: Any) -> str:
    value = str(raw_kind or "").strip().lower()
    return value if value in ALLOWED_SIGNAL_KINDS else "discussion"


def build_public_item(signal: Any) -> dict[str, str] | None:
    """Build a public projection from allowlisted metadata only."""
    if not isinstance(signal, dict):
        return None
    kind = validated_signal_kind(signal.get("signal_kind"))
    summary = (
        "A commercial supply discussion was identified."
        if kind == "potential_opportunity"
        else "A community research or coordination signal was recorded."
    )
    return {
        "platform": validated_public_platform(signal.get("platform")),
        "signal_kind": kind,
        "summary": summary,
    }


def _valid_contact_route(value: Any) -> bool:
    contact = str(value or "").strip()
    lowered = contact.lower()
    if not contact or lowered in {"pending", "pending-contact", "unknown", "n/a", "none", "tbd"}:
        return False
    if EMAIL_RE.fullmatch(contact) or PHONE_RE.fullmatch(contact):
        return True
    if not contact.startswith("https://"):
        return False
    try:
        parsed = urlsplit(contact)
        return (
            parsed.scheme == "https"
            and bool(parsed.hostname)
            and parsed.username is None
            and parsed.password is None
            and parsed.port in (None, 443)
            and not parsed.fragment
            and not any(ch.isspace() for ch in contact)
        )
    except ValueError:
        return False


def _valid_provenance(value: Any) -> bool:
    if not isinstance(value, dict):
        return False
    source = str(value.get("source") or "").strip()
    collected_at = str(value.get("collected_at") or "").strip()
    permission_basis = str(value.get("permission_basis") or "").strip()
    if source.lower() in WEAK_PROVENANCE_VALUES or len(source) < 5:
        return False
    if permission_basis not in ALLOWED_PERMISSION_BASES:
        return False
    try:
        datetime.fromisoformat(collected_at.replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return False
    return True


def extract_internal_review_item(
    candidate: Any,
    *,
    server_authenticated_actor_id: str | None = None,
) -> tuple[dict[str, Any] | None, str | None]:
    """Return a restricted under-review item; never changes lifecycle state."""
    if not isinstance(candidate, dict):
        return None, "malformed_candidate_record"
    if str(candidate.get("qualification_status") or "").strip() != "under_review":
        return None, "status_not_under_review"

    lead_id = str(candidate.get("lead_id") or candidate.get("verified_lead_id") or "").strip()
    if not lead_id:
        return None, "missing_persistent_lead_id"

    claimed_actor = str(candidate.get("source_actor_id") or "").strip()
    trusted_actor = str(server_authenticated_actor_id or "").strip()
    if not claimed_actor or not trusted_actor or claimed_actor != trusted_actor:
        return None, "source_actor_not_authenticated_or_mismatched"

    company_name = " ".join(str(candidate.get("company_name") or "").split())
    if len(company_name) < 2 or candidate.get("company_identity_verified") is not True:
        return None, "company_identity_not_verified"

    buyer_requirement = " ".join(str(candidate.get("buyer_requirement") or "").split())
    if len(buyer_requirement) < 3:
        return None, "missing_buyer_requirement"

    contact_route = str(candidate.get("contact_route") or "").strip()
    if candidate.get("contact_route_verified") is not True or not _valid_contact_route(contact_route):
        return None, "contact_route_not_verified_or_invalid"

    provenance = candidate.get("evidence_provenance")
    if not _valid_provenance(provenance):
        return None, "weak_or_missing_evidence_provenance"

    raw_region = " ".join(str(candidate.get("region_status") or candidate.get("region") or "").split())
    region_status = "unknown" if not raw_region or raw_region.lower() == "global" else raw_region
    volume_evidence = " ".join(str(candidate.get("volume_evidence") or "").split()) or "none_recorded"

    return {
        "lead_id": lead_id,
        "qualification_status": "under_review",
        "company_name": company_name,
        "buyer_requirement": buyer_requirement,
        "contact_route": contact_route,
        "region_status": region_status,
        "volume_evidence": volume_evidence,
        "evidence_provenance": provenance,
        "source_actor_id": trusted_actor,
        "outreach_ready": False,
    }, None


def split_v27_streams(
    signals: list[Any],
    candidates: list[Any],
    *,
    server_authenticated_actor_id: str | None = None,
) -> dict[str, Any]:
    public_items = [item for signal in (signals or []) if (item := build_public_item(signal)) is not None]
    internal_items: list[dict[str, Any]] = []
    excluded: list[dict[str, str]] = []
    for candidate in candidates or []:
        item, reason = extract_internal_review_item(
            candidate,
            server_authenticated_actor_id=server_authenticated_actor_id,
        )
        if item is not None:
            internal_items.append(item)
        else:
            excluded.append({"reason": reason or "excluded"})
    return {
        "public_stream": public_items,
        "internal_review_stream": internal_items,
        "excluded_candidates": excluded,
    }
