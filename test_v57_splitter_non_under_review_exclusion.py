from v27_stream_splitter import split_v27_streams


def _candidate(lead_id, status):
    return {
        "lead_id": lead_id,
        "qualification_status": status,
        "company_name": "Verified Marine Buyer",
        "company_identity_verified": True,
        "buyer_requirement": "Bulk marine fuel supply",
        "contact_route": "procurement@example.org",
        "contact_route_verified": True,
        "region": "Singapore",
        "evidence_provenance": {
            "source": "public_business_source:company_site",
            "collected_at": "2026-12-07T06:00:00Z",
            "permission_basis": "public_business_source",
        },
        "source_actor_id": "trusted-agent-01",
    }


def test_split_v27_streams_excludes_every_non_under_review_status():
    excluded_statuses = [
        "new_unverified",
        "evidence_pending",
        "qualified",
        "contact_authorized",
        "outreach_approved",
        "converted",
        "disqualified",
    ]
    candidates = [_candidate(f"lead_{status}", status) for status in excluded_statuses]
    candidates.append(_candidate("lead_under_review", "under_review"))

    out = split_v27_streams(
        [], candidates, server_authenticated_actor_id="trusted-agent-01"
    )

    assert [item["lead_id"] for item in out["internal_review_stream"]] == [
        "lead_under_review"
    ]
    routed = out["internal_review_stream"][0]
    assert routed["qualification_status"] == "under_review"
    assert routed["outreach_ready"] is False
    assert [item["reason"] for item in out["excluded_candidates"]] == [
        "status_not_under_review"
    ] * len(excluded_statuses)
    assert [item["qualification_status"] for item in candidates] == (
        excluded_statuses + ["under_review"]
    )
