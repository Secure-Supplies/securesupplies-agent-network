from v27_stream_splitter import split_v27_streams


def _candidate(lead_id, contact_route, verified=True):
    return {
        "lead_id": lead_id,
        "qualification_status": "under_review",
        "company_name": "Test Marine Buyer",
        "company_identity_verified": True,
        "buyer_requirement": "Bulk marine fuel supply",
        "contact_route": contact_route,
        "contact_route_verified": verified,
        "region_status": "Singapore",
        "evidence_provenance": {
            "source": "public_business_source:company_site",
            "collected_at": "2026-12-07T06:00:00Z",
            "permission_basis": "public_business_source",
        },
        "source_actor_id": "trusted-agent-01",
    }


def test_splitter_excludes_missing_blank_and_placeholder_contact_routes():
    candidates = [
        _candidate("lead_blank", "   "),
        _candidate("lead_tbd", "tbd"),
        _candidate("lead_pending", "pending-contact"),
        _candidate("lead_unverified", "procurement@example.org", verified=False),
        _candidate("lead_valid_fixture", "procurement@example.org", verified=True),
    ]
    result = split_v27_streams(
        [], candidates, server_authenticated_actor_id="trusted-agent-01"
    )
    assert [x["lead_id"] for x in result["internal_review_stream"]] == ["lead_valid_fixture"]
    assert result["internal_review_stream"][0]["outreach_ready"] is False
    assert result["internal_review_stream"][0]["qualification_status"] == "under_review"
    reasons = [x["reason"] for x in result["excluded_candidates"]]
    assert reasons == ["contact_route_not_verified_or_invalid"] * 4
