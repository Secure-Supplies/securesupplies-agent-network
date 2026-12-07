from v27_stream_splitter import split_v27_streams


def _candidate(lead_id, actor_id):
    return {
        "lead_id": lead_id,
        "qualification_status": "under_review",
        "company_name": "Test Hydrogen Equipment Buyer",
        "company_identity_verified": True,
        "buyer_requirement": "Hydrogen fuel cell modules",
        "contact_route": "procurement@example.org",
        "contact_route_verified": True,
        "region_status": "Texas",
        "evidence_provenance": {
            "source": "public_business_source:verified_rfq",
            "collected_at": "2026-12-07T06:00:00Z",
            "permission_basis": "public_business_source",
        },
        "source_actor_id": actor_id,
    }


def test_splitter_rejects_missing_and_mismatched_claimed_actors():
    result = split_v27_streams(
        [],
        [
            _candidate("lead_missing_actor", ""),
            _candidate("lead_unauth_actor", "unauth-agent-99"),
            _candidate("lead_authenticated_actor", "trusted-agent-01"),
        ],
        server_authenticated_actor_id="trusted-agent-01",
    )
    assert [x["lead_id"] for x in result["internal_review_stream"]] == [
        "lead_authenticated_actor"
    ]
    assert result["internal_review_stream"][0]["outreach_ready"] is False
    assert result["internal_review_stream"][0]["qualification_status"] == "under_review"
    assert [x["reason"] for x in result["excluded_candidates"]] == [
        "source_actor_not_authenticated_or_mismatched",
        "source_actor_not_authenticated_or_mismatched",
    ]


def test_splitter_rejects_all_candidates_when_server_actor_context_is_absent():
    result = split_v27_streams(
        [], [_candidate("lead_no_server_context", "trusted-agent-01")]
    )
    assert result["internal_review_stream"] == []
    assert result["excluded_candidates"] == [
        {"reason": "source_actor_not_authenticated_or_mismatched"}
    ]
