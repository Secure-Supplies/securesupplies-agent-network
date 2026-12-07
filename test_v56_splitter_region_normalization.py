from v27_stream_splitter import split_v27_streams


def _candidate(lead_id, region):
    return {
        "lead_id": lead_id,
        "qualification_status": "under_review",
        "company_name": "Verified Marine Buyer",
        "company_identity_verified": True,
        "buyer_requirement": "Bulk marine fuel supply",
        "contact_route": "procurement@example.org",
        "contact_route_verified": True,
        "region": region,
        "evidence_provenance": {
            "source": "public_business_source:company_site",
            "collected_at": "2026-12-07T06:00:00Z",
            "permission_basis": "public_business_source",
        },
        "source_actor_id": "trusted-agent-01",
    }


def test_split_v27_streams_normalizes_global_and_blank_regions():
    candidates = [
        _candidate("lead_global", "Global"),
        _candidate("lead_blank", "   "),
        _candidate("lead_singapore", "Singapore"),
    ]
    out = split_v27_streams(
        [], candidates, server_authenticated_actor_id="trusted-agent-01"
    )
    by_id = {item["lead_id"]: item for item in out["internal_review_stream"]}
    assert set(by_id) == {"lead_global", "lead_blank", "lead_singapore"}
    assert by_id["lead_global"]["region_status"] == "unknown"
    assert by_id["lead_blank"]["region_status"] == "unknown"
    assert by_id["lead_singapore"]["region_status"] == "Singapore"
    assert all(item["outreach_ready"] is False for item in by_id.values())
    assert all(item["qualification_status"] == "under_review" for item in by_id.values())
