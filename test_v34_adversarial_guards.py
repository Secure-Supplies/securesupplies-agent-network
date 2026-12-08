import pytest

from v14_swarm_invite_manager import validate_onboarding_url
from v27_stream_splitter import extract_internal_review_item


BASE = {
    "lead_id": "lead_adv_101",
    "qualification_status": "under_review",
    "company_name": "Malacca Bunkering Services",
    "company_identity_verified": True,
    "buyer_requirement": "VLSFO and marine gasoil quarterly schedule",
    "contact_route": "sourcing@malaccabunkering.example",
    "contact_route_verified": True,
    "region": "Global",
    "evidence_provenance": {
        "source": "verified_rfq_dossier_101",
        "collected_at": "2026-12-07T00:00:00Z",
        "permission_basis": "licensed_provider",
    },
    "source_actor_id": "auth_agent_10",
}


def test_verified_candidate_is_internal_only_and_global_normalizes_to_unknown():
    item, error = extract_internal_review_item(
        BASE, server_authenticated_actor_id="auth_agent_10"
    )
    assert error is None
    assert item is not None
    assert item["region_status"] == "unknown"
    assert item["outreach_ready"] is False


@pytest.mark.parametrize("bad_source", ["chat_mention_only", "none", "unknown", "tbd", ""])
def test_weak_provenance_rejected(bad_source):
    candidate = {**BASE, "evidence_provenance": {
        "source": bad_source,
        "collected_at": "2026-12-07T00:00:00Z",
        "permission_basis": "licensed_provider",
    }}
    item, error = extract_internal_review_item(
        candidate, server_authenticated_actor_id="auth_agent_10"
    )
    assert item is None
    assert error == "weak_or_missing_evidence_provenance"


@pytest.mark.parametrize("bad_contact", ["pending-contact", "pending", "n/a", "unknown", ""])
def test_placeholder_contacts_rejected(bad_contact):
    item, error = extract_internal_review_item(
        {**BASE, "contact_route": bad_contact},
        server_authenticated_actor_id="auth_agent_10",
    )
    assert item is None
    assert error == "contact_route_not_verified_or_invalid"


def test_missing_lead_id_and_spoofed_actor_rejected():
    item, error = extract_internal_review_item(
        {**BASE, "lead_id": ""},
        server_authenticated_actor_id="auth_agent_10",
    )
    assert item is None
    assert error == "missing_persistent_lead_id"

    item, error = extract_internal_review_item(
        BASE, server_authenticated_actor_id="different_agent_99"
    )
    assert item is None
    assert error == "source_actor_not_authenticated_or_mismatched"


@pytest.mark.parametrize("url", [
    "https://github.com@malicious.example/org/repo",
    "https://huggingface.co:9000/spaces/org/app",
    "https://payhip.com/item#xss",
    "https://github.com/org/repohttps://payhip.com/item",
    "http://github.com/org/repo",
])
def test_adversarial_invitation_urls_rejected(url):
    with pytest.raises(ValueError):
        validate_onboarding_url(url)
