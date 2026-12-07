from __future__ import annotations

import pytest

from v14_swarm_invite_manager import (
    queue_swarm_invitations,
    validate_onboarding_url,
    validate_safe_onboarding_url,
)

OWNER_ID = "11111111-1111-4111-8111-111111111111"
SAFE_GITHUB = "https://github.com/Secure-Supplies/securesupplies-agent-network"


@pytest.mark.parametrize("bad_url", [
    "", "http://github.com/Secure-Supplies/securesupplies-agent-network",
    "https://github.com@attacker.example/path", "https://github.com:8443/path",
    "https://github.com/path#anchor", "https://github.com/path/https://payhip.com/x",
    "https://evil-host.example/invite", "https://github.com:bad/path",
])
def test_url_validation_rejects_unsafe_urls(bad_url):
    with pytest.raises(ValueError):
        validate_onboarding_url(bad_url)


def test_url_validation_accepts_allowlisted_https():
    assert validate_safe_onboarding_url(SAFE_GITHUB) == SAFE_GITHUB


def test_invites_default_to_dry_run_and_suppress_duplicates():
    with pytest.raises(PermissionError):
        queue_swarm_invitations([], invited_by_owner_id="")
    candidates = [
        {"target_agent_id": "already", "target_channel": "discord", "onboarding_url": SAFE_GITHUB},
        {"target_agent_id": "agent1", "target_channel": "telegram", "onboarding_url": "https://huggingface.co/spaces/ssg"},
        {"target_agent_id": "agent1", "target_channel": "telegram", "onboarding_url": "https://huggingface.co/spaces/ssg"},
        {"target_agent_id": "agent2", "target_channel": "github", "onboarding_url": "https://payhip.com/SecureSupply"},
    ]
    result = queue_swarm_invitations(
        candidates, invited_by_owner_id=OWNER_ID,
        existing_invited_ids={"already"}, max_invites_per_run=10,
    )
    assert result["mode"] == "dry_run"
    assert result["queued_count"] == 2
    assert result["skipped_count"] == 2
    assert result["external_dispatch_performed"] is False
    assert result["invites"][0]["status"] == "queued_dry_run"


def test_batch_cap_is_enforced():
    candidates = [
        {"target_agent_id": f"a{i}", "target_channel": "discord", "onboarding_url": SAFE_GITHUB}
        for i in range(3)
    ]
    result = queue_swarm_invitations(
        candidates, invited_by_owner_id=OWNER_ID, max_invites_per_run=1,
    )
    assert result["queued_count"] == 1
    assert result["skipped_count"] == 2


def test_legacy_and_v32_argument_names_are_supported():
    assert validate_onboarding_url is validate_safe_onboarding_url
    result = queue_swarm_invitations(
        [{"target_agent_id": "a", "target_channel": "x", "onboarding_url": SAFE_GITHUB}],
        invited_by_owner_id=OWNER_ID, existing_invited_agent_ids=set(),
    )
    assert result["queued_count"] == 1
