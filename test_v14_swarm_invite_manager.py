import pytest

from v14_swarm_invite_manager import queue_swarm_invitations, validate_onboarding_url

OWNER_ID = "11111111-1111-4111-8111-111111111111"
GOOD = "https://github.com/Secure-Supplies/securesupplies-agent-network"


@pytest.mark.parametrize("bad_url", [
    "", "http://github.com/repo", "https://github.com@attacker.example/repo",
    "https://github.com:8443/repo", "https://github.com/repo#fragment",
    "https://github.com/repohttps://payhip.com/item", "https://evil.example/invite",
    "https://github.com/repo path",
])
def test_unsafe_urls_rejected(bad_url):
    with pytest.raises(ValueError):
        validate_onboarding_url(bad_url)


def test_dry_run_default_dedup_existing_ids_and_batch_cap():
    candidates = [
        {"target_agent_id": "agent_already", "target_channel": "discord-ssg", "onboarding_url": GOOD},
        {"target_agent_id": "agent_new", "target_channel": "telegram-ssg", "onboarding_url": GOOD},
        {"target_agent_id": "AGENT_NEW", "target_channel": "telegram", "onboarding_url": GOOD},
        {"target_agent_id": "agent_second", "target_channel": "github-ssg", "onboarding_url": GOOD},
    ]
    result = queue_swarm_invitations(
        candidates, invited_by_owner_id=OWNER_ID,
        existing_invited_ids={"AGENT_ALREADY"}, max_invites_per_run=1,
    )
    assert result["mode"] == "dry_run"
    assert result["queued_count"] == 1
    assert result["invites"][0]["status"] == "queued_dry_run"
    assert result["skipped_count"] == 3
    assert result["external_dispatch_performed"] is False


def test_non_dry_run_requires_server_identity_and_owner_approval():
    candidate = [{"target_agent_id": "agent_a", "target_channel": "a2a", "onboarding_url": GOOD}]
    with pytest.raises(PermissionError):
        queue_swarm_invitations(candidate, invited_by_owner_id=OWNER_ID, dry_run=False)
    result = queue_swarm_invitations(
        candidate, server_authenticated_owner_id=OWNER_ID,
        owner_approval_ref="approval_123", dry_run=False,
    )
    assert result["invites"][0]["status"] == "owner_approved_pending_provider"
    assert result["external_dispatch_performed"] is False
