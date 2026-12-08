from v27_stream_splitter import split_v27_streams


def _candidate(lead_id, provenance):
    return {
        "lead_id": lead_id,
        "qualification_status": "under_review",
        "company_name": "Test Industrial Gas Buyer",
        "company_identity_verified": True,
        "buyer_requirement": "Industrial nitrogen supply",
        "contact_route": "procurement@example.org",
        "contact_route_verified": True,
        "region_status": "Texas",
        "evidence_provenance": provenance,
        "source_actor_id": "trusted-agent-01",
    }


def test_splitter_rejects_weak_provenance_and_keeps_strong_candidate_internal():
    strong = {
        "source": "public_business_source:verified_rfq",
        "collected_at": "2026-12-07T06:00:00Z",
        "permission_basis": "public_business_source",
    }
    weak_chat = {
        "source": "chat_mention_only",
        "collected_at": "2026-12-07T06:00:00Z",
        "permission_basis": "public_business_source",
    }
    weak_rumor = {
        "source": "unverified_rumor",
        "collected_at": "2026-12-07T06:00:00Z",
        "permission_basis": "public_business_source",
    }
    result = split_v27_streams(
        [],
        [
            _candidate("lead_chat", weak_chat),
            _candidate("lead_rumor", weak_rumor),
            _candidate("lead_strong", strong),
        ],
        server_authenticated_actor_id="trusted-agent-01",
    )
    assert [x["lead_id"] for x in result["internal_review_stream"]] == ["lead_strong"]
    assert result["internal_review_stream"][0]["outreach_ready"] is False
    assert result["internal_review_stream"][0]["qualification_status"] == "under_review"
    assert [x["reason"] for x in result["excluded_candidates"]] == [
        "weak_or_missing_evidence_provenance",
        "weak_or_missing_evidence_provenance",
    ]
