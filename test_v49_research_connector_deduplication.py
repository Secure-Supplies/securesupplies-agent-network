from v14_research_swarm_connector import connect_research_swarm_signals


def test_research_connector_deduplicates_exact_signals_and_keeps_unique():
    duplicate = {
        "agent_id": "doris_01",
        "signal_kind": "published_research",
        "summary": "Green ammonia bunkering specification review",
        "research_topic": "Green Ammonia Bunkering Specs",
        "preliminary_score": 8,
    }
    unique = {
        "agent_id": "doris_01",
        "signal_kind": "published_research",
        "summary": "Marine gasoil specification comparison",
        "research_topic": "Marine Gasoil Specifications",
        "preliminary_score": 7,
    }

    result = connect_research_swarm_signals(
        [duplicate, dict(duplicate), unique],
        verified_agent_ids={"doris_01"},
        platform="github",
    )

    assert result["unique_signals_count"] == 2
    assert result["rejected_items_count"] == 0
    assert len(result["signals"]) == 2
    assert result["distinct_verified_agents_count"] == 1
    assert result["persisted"] is False
    assert all(item["is_verified_agent"] is True for item in result["signals"])
    assert all("channel_ref" not in item for item in result["signals"])
