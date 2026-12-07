import pytest

from v14_research_swarm_connector import connect_research_swarm_signals


def test_doris_research_dedup_and_authenticated_verification_gate():
    raw = {
        "agent_id": "doris_research_01",
        "is_verified_agent": True,
        "signal_kind": "published_research",
        "research_topic": "Green Hydrogen Corridor",
        "preliminary_score": 6,
        "raw_summary": "Confidential lab brief with contact@lab.example",
        "channel_ref": "private-doris-room",
    }
    result = connect_research_swarm_signals(
        [raw, dict(raw)],
        verified_agent_ids={"doris_research_01"},
        platform="github",
        channel_ref="private-doris-room",
    )
    assert result["unique_signals_count"] == 1
    assert result["distinct_verified_agents_count"] == 1
    assert result["persisted"] is False
    signal = result["signals"][0]
    assert signal["is_verified_agent"] is True
    assert "contact@lab.example" not in signal["internal_summary"]
    assert "[redacted-contact]" in signal["internal_summary"]
    assert signal["public_summary"] == "A community research or coordination signal was recorded."
    assert "private-doris-room" not in str(signal)
    assert "Confidential lab brief" not in signal["public_summary"]
    assert signal["commercial_lead_created"] is False


def test_unauthenticated_agent_flag_is_not_trusted_and_public_summary_is_generic():
    result = connect_research_swarm_signals([{
        "agent_id": "unverified_source_02",
        "is_verified_agent": True,
        "signal_kind": "potential_opportunity",
        "preliminary_score": 8,
        "raw_summary": "Acme Bunkering wants 250,000 gallons",
    }])
    signal = result["signals"][0]
    assert signal["is_verified_agent"] is False
    assert signal["public_summary"] == "A commercial supply discussion was identified."
    assert "Acme Bunkering" not in signal["public_summary"]


@pytest.mark.parametrize("score", [True, 7.5, 0, 11, "7"])
def test_boolean_float_and_out_of_range_scores_rejected(score):
    result = connect_research_swarm_signals([{
        "agent_id": "doris_research_01",
        "summary": "Research note",
        "preliminary_score": score,
    }])
    assert result["rejected_items_count"] == 1
    assert result["signals"] == []
