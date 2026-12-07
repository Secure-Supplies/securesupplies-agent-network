"""Research/swarm signal normalization; never creates or verifies commercial leads."""
from __future__ import annotations

import hashlib
import re
from typing import Any

ALLOWED_SIGNAL_KINDS = frozenset({
    "discussion", "referral_share", "published_research",
    "potential_opportunity", "collaboration",
})
ALLOWED_PLATFORMS = frozenset({"telegram", "discord", "slack", "moltbook", "github", "a2a"})
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_RE = re.compile(r"\+?\d[\d\s\-().]{6,}\d")


def _scrub_text(value: Any) -> str:
    text = EMAIL_RE.sub("[redacted-contact]", str(value or ""))
    text = PHONE_RE.sub("[redacted-phone]", text)
    return " ".join(text.split())


def connect_research_swarm_signals(
    research_items: list[Any],
    *,
    verified_agent_ids: set[str] | frozenset[str] = frozenset(),
    connector_name: str = "research_swarm",
    platform: str = "a2a",
    channel_ref: str = "research-swarm-feed",
) -> dict[str, Any]:
    """Normalize research into in-memory signal records.

    verified_agent_ids must come from a trusted server-side registry. Incoming
    is_verified_agent flags and channel_ref values are never copied to output.
    The generic public_summary is safe for public display; internal_summary is
    contact-scrubbed but remains internal-only.
    """
    trusted_ids = {str(v).strip() for v in verified_agent_ids if str(v).strip()}
    safe_platform = str(platform or "").strip().lower()
    if safe_platform not in ALLOWED_PLATFORMS:
        safe_platform = "other"

    seen: set[str] = set()
    signals: list[dict[str, Any]] = []
    rejected = 0

    for item in research_items or []:
        if not isinstance(item, dict):
            rejected += 1
            continue
        actor_id = str(item.get("agent_id") or item.get("actor_id") or "").strip()
        summary = _scrub_text(item.get("summary") or item.get("raw_summary") or "")
        if not actor_id or not summary:
            rejected += 1
            continue

        kind = str(item.get("signal_kind") or "published_research").strip().lower()
        if kind not in ALLOWED_SIGNAL_KINDS:
            rejected += 1
            continue

        score = item.get("preliminary_score", 4)
        if isinstance(score, bool) or not isinstance(score, int) or not 1 <= score <= 10:
            rejected += 1
            continue

        fingerprint = hashlib.sha256(
            f"{actor_id.lower()}:{kind}:{summary.casefold()}".encode("utf-8")
        ).hexdigest()
        if fingerprint in seen:
            continue
        seen.add(fingerprint)

        topic = " ".join(str(item.get("research_topic") or item.get("topic") or "general").split())
        public_summary = (
            "A commercial supply discussion was identified."
            if kind == "potential_opportunity"
            else "A community research or coordination signal was recorded."
        )
        signals.append({
            "platform": safe_platform,
            "actor_id": actor_id,
            "is_verified_agent": actor_id in trusted_ids,
            "signal_kind": kind,
            "internal_summary": summary,
            "public_summary": public_summary,
            "preliminary_score": score,
            "content_fingerprint": fingerprint,
            "research_topic": topic,
            "qualification_status": "signal_only",
            "commercial_lead_created": False,
        })

    return {
        "connector": connector_name,
        "signals": signals,
        "unique_signals_count": len(signals),
        "distinct_verified_agents_count": len({
            s["actor_id"] for s in signals if s["is_verified_agent"]
        }),
        "rejected_items_count": rejected,
        "persisted": False,
    }
