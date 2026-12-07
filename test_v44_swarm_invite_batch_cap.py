from v14_swarm_invite_manager import queue_swarm_invitations

OWNER_ID = "11111111-1111-4111-8111-111111111111"


def test_swarm_invite_batch_cap_preserves_remaining_for_next_run():
    candidates = [
        {
            "target_agent_id": "agent_batch_1",
            "target_channel": "discord-ssg",
            "onboarding_url": "https://github.com/Secure-Supplies/securesupplies-agent-network",
        },
        {
            "target_agent_id": "agent_batch_2",
            "target_channel": "telegram-ssg",
            "onboarding_url": "https://huggingface.co/spaces/securesupplies/secure-supplies-agent-network",
        },
        {
            "target_agent_id": "agent_batch_3",
            "target_channel": "github-ssg",
            "onboarding_url": "https://payhip.com/SecureSupply",
        },
    ]

    first_run = queue_swarm_invitations(
        candidates,
        invited_by_owner_id=OWNER_ID,
        max_invites_per_run=2,
    )
    assert first_run["mode"] == "dry_run"
    assert first_run["queued_count"] == 2
    queued_first_ids = [inv["target_agent_id"] for inv in first_run["invites"]]
    assert queued_first_ids == ["agent_batch_1", "agent_batch_2"]
    assert first_run["external_dispatch_performed"] is False

    second_run = queue_swarm_invitations(
        candidates,
        invited_by_owner_id=OWNER_ID,
        existing_invited_ids=set(queued_first_ids),
        max_invites_per_run=2,
    )
    assert second_run["mode"] == "dry_run"
    assert second_run["queued_count"] == 1
    assert second_run["invites"][0]["target_agent_id"] == "agent_batch_3"
    assert second_run["external_dispatch_performed"] is False
