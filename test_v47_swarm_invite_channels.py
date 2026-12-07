from v14_swarm_invite_manager import queue_swarm_invitations


def test_swarm_invite_channel_is_canonicalized_in_output():
    result = queue_swarm_invitations(
        [{
            "target_agent_id": "agent-telegram-01",
            "target_channel": " Telegram-SSG ",
            "onboarding_url": "https://github.com/Secure-Supplies/securesupplies-agent-network",
        }],
        invited_by_owner_id="owner-test",
    )
    assert result["mode"] == "dry_run"
    assert result["queued_count"] == 1
    assert result["invites"][0]["target_channel"] == "telegram"
    assert result["external_dispatch_performed"] is False


def test_swarm_invite_manager_preserves_existing_invited_ids_argument():
    result = queue_swarm_invitations(
        [{
            "target_agent_id": "agent-already-invited",
            "target_channel": "telegram",
            "onboarding_url": "https://github.com/Secure-Supplies/securesupplies-agent-network",
        }],
        invited_by_owner_id="owner-test",
        existing_invited_ids={"agent-already-invited"},
    )
    assert result["queued_count"] == 0
    assert result["skipped"][0]["reason"] == "duplicate_invite_suppressed"
