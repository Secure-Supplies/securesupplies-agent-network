import pytest

from v14_research_swarm_connector import connect_research_swarm_signals


def test_research_connector_deduplicates_cross_channel_and_uses_trusted_registry():
    item = {
        "agent_id": "agent_01",
        "is_verified_agent": True,
        "signal_kind": "published_research",
        "preliminary_score": 6,
        "summary": "Researcher contact research@example.org +1-555-010-2030",
    }
    result = connect_research_swarm_signals(
        [item, item],
        verified_agent_ids={"agent_01"},
        platform="telegram",
        channel_ref="public-room",
    )
    assert result["unique_signals_count"] == 1
    assert result["distinct_verified_agents_count"] == 1
    assert result["persisted"] is False
    summary = result["signals"][0]["internal_summary"]
    assert "research@example.org" not in summary
    assert "+1-555-010-2030" not in summary
    assert "[redacted-contact]" in summary
    assert "[redacted-phone]" in summary
    assert result["signals"][0]["commercial_lead_created"] is False


def test_incoming_verification_flag_is_not_trusted():
    result = connect_research_swarm_signals([{
        "agent_id": "unknown-agent",
        "is_verified_agent": True,
        "summary": "Published research summary",
    }])
    assert result["signals"][0]["is_verified_agent"] is False
    assert result["distinct_verified_agents_count"] == 0


@pytest.mark.parametrize("score", [True, 0, 11, 2.5, "7"])
def test_invalid_scores_are_rejected(score):
    result = connect_research_swarm_signals([{
        "agent_id": "agent_01",
        "summary": "Published research summary",
        "preliminary_score": score,
    }])
    assert result["rejected_items_count"] == 1
    assert result["signals"] == []


import pytest

from v14_swarm_invite_manager import queue_swarm_invitations, validate_safe_onboarding_url

OWNER = "11111111-1111-4111-8111-111111111111"
GOOD = "https://github.com/Secure-Supplies/securesupplies-agent-network"


@pytest.mark.parametrize("bad_url", [
    "http://github.com/Secure-Supplies",
    "https://github.com@attacker.example/repo",
    "https://github.com:8443/Secure-Supplies",
    "https://github.com/Secure-Supplies#fragment",
    "https://github.com/Secure-Supplies?next=https://evil.example",
    "https://127.0.0.1/repo",
    "https://untrusted.example/repo",
    "https://github.com/a https://evil.example",
])
def test_unsafe_urls_rejected(bad_url):
    with pytest.raises(ValueError):
        validate_safe_onboarding_url(bad_url)


def test_default_dry_run_duplicate_suppression_and_batch_cap():
    candidates = [
        {"target_agent_id": "agent_alpha", "target_channel": "discord", "onboarding_url": GOOD},
        {"target_agent_id": "agent_alpha", "target_channel": "discord", "onboarding_url": GOOD},
        {"target_agent_id": "agent_beta", "target_channel": "telegram", "onboarding_url": GOOD},
    ]
    result = queue_swarm_invitations(candidates, server_authenticated_owner_id=OWNER, max_invites_per_run=1)
    assert result["mode"] == "dry_run"
    assert result["queued_count"] == 1
    assert result["invites"][0]["status"] == "queued_dry_run"
    assert result["skipped_count"] == 2
    assert result["external_dispatch_performed"] is False


def test_persistent_duplicate_and_channel_validation():
    result = queue_swarm_invitations(
        [{"target_agent_id": "agent_alpha", "target_channel": "email", "onboarding_url": GOOD}],
        server_authenticated_owner_id=OWNER,
        existing_invited_agent_ids={"AGENT_ALPHA"},
    )
    assert result["queued_count"] == 0
    assert result["skipped"][0]["reason"] == "invalid_agent_id_or_channel"


def test_live_queue_requires_approval_and_still_does_not_dispatch():
    candidate = [{"target_agent_id": "agent_alpha", "target_channel": "a2a", "onboarding_url": GOOD}]
    with pytest.raises(PermissionError):
        queue_swarm_invitations(candidate, server_authenticated_owner_id=OWNER, dry_run=False)
    result = queue_swarm_invitations(
        candidate,
        server_authenticated_owner_id=OWNER,
        dry_run=False,
        owner_approval_ref="approval_123",
    )
    assert result["invites"][0]["status"] == "owner_approved_pending_provider"
    assert result["external_dispatch_performed"] is False
