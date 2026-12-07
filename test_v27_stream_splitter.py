import pytest

from v27_stream_splitter import (
    build_public_item,
    extract_internal_review_item,
    split_v27_streams,
)


def valid_candidate(**overrides):
    candidate = {
        "lead_id": "lead_001",
        "qualification_status": "under_review",
        "company_name": "Andaman Maritime Logistics",
        "company_identity_verified": True,
        "buyer_requirement": "ULSD supply for marine fleet",
        "contact_route": "procurement@example.org",
        "contact_route_verified": True,
        "evidence_provenance": {
            "source": "public_business_source:company_site",
            "collected_at": "2026-12-07T06:00:00Z",
            "permission_basis": "public_business_source",
        },
        "source_actor_id": "trusted-agent-01",
        "region_status": "Global",
        "volume_evidence": "",
    }
    candidate.update(overrides)
    return candidate


def test_public_projection_omits_raw_text_channel_company_and_verification():
    signal = {
        "platform": "TELEGRAM",
        "signal_kind": "potential_opportunity",
        "raw_summary": "Private company Acme, buyer Jane, jane@example.org, 500,000 gal",
        "channel_ref": "private-channel-123",
        "company_name": "Acme",
        "buyer_authority": "Jane Buyer",
        "is_verified_agent": True,
    }
    item = build_public_item(signal)
    assert item == {
        "platform": "telegram",
        "signal_kind": "potential_opportunity",
        "summary": "A commercial supply discussion was identified.",
    }
    assert not ({"raw_summary", "channel_ref", "company_name", "buyer_authority", "is_verified_agent"} & item.keys())


def test_internal_candidate_requires_verified_identity_contact_and_structured_provenance():
    item, reason = extract_internal_review_item(
        valid_candidate(),
        server_authenticated_actor_id="trusted-agent-01",
    )
    assert reason is None
    assert item["lead_id"] == "lead_001"
    assert item["region_status"] == "unknown"
    assert item["outreach_ready"] is False
    assert item["qualification_status"] == "under_review"


@pytest.mark.parametrize(
    "overrides, expected",
    [
        ({"company_identity_verified": False}, "company_identity_not_verified"),
        ({"contact_route_verified": False}, "contact_route_not_verified_or_invalid"),
        ({"contact_route": "pending"}, "contact_route_not_verified_or_invalid"),
        ({"evidence_provenance": "chat_mention_only"}, "weak_or_missing_evidence_provenance"),
        ({"evidence_provenance": {"source": "rumor", "collected_at": "2026-12-07T06:00:00Z", "permission_basis": "public_business_source"}}, "weak_or_missing_evidence_provenance"),
        ({"lead_id": ""}, "missing_persistent_lead_id"),
    ],
)
def test_internal_candidate_rejects_incomplete_evidence(overrides, expected):
    item, reason = extract_internal_review_item(
        valid_candidate(**overrides),
        server_authenticated_actor_id="trusted-agent-01",
    )
    assert item is None
    assert reason == expected


def test_claimed_actor_cannot_self_authenticate():
    item, reason = extract_internal_review_item(valid_candidate(), server_authenticated_actor_id=None)
    assert item is None
    assert reason == "source_actor_not_authenticated_or_mismatched"


def test_actor_mismatch_is_rejected():
    item, reason = extract_internal_review_item(
        valid_candidate(),
        server_authenticated_actor_id="different-agent",
    )
    assert item is None
    assert reason == "source_actor_not_authenticated_or_mismatched"


def test_non_under_review_record_is_not_routed_or_advanced():
    candidate = valid_candidate(qualification_status="qualified")
    item, reason = extract_internal_review_item(
        candidate,
        server_authenticated_actor_id="trusted-agent-01",
    )
    assert item is None
    assert reason == "status_not_under_review"
    assert candidate["qualification_status"] == "qualified"


def test_splitter_handles_malformed_public_and_internal_inputs():
    result = split_v27_streams(
        [None, {"platform": "unlisted", "signal_kind": "invalid", "summary": "private"}],
        [None, valid_candidate()],
        server_authenticated_actor_id="trusted-agent-01",
    )
    assert result["public_stream"][0]["platform"] == "other"
    assert result["public_stream"][0]["signal_kind"] == "discussion"
    assert len(result["internal_review_stream"]) == 1
    assert result["excluded_candidates"] == [{"reason": "malformed_candidate_record"}]
