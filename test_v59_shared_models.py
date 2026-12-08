from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import datetime, timezone

import pytest

from ssg_v59_shared_models import (
    ALLOWED_PAYMENT_CHANNELS,
    ALLOWED_REVENUE_STREAMS,
    ALLOWED_VERTICALS,
    ActivityEventRecord,
    ActivityType,
    AgentLifecycleState,
    CommercialLeadSchema,
    CommercialVertical,
    PaymentChannel,
    ReconciledPaymentSchema,
    RevenueStream,
    TaskEvidenceSchema,
    build_agent_key,
    normalize_region,
)


@pytest.mark.parametrize(
    "platform,agent_id,expected_key",
    [
        ("Telegram", "agent_42", ("telegram", "agent_42")),
        ("  DISCORD ", "  bot_99  ", ("discord", "bot_99")),
        ("slack", "U123ABC", ("slack", "U123ABC")),
    ],
)
def test_build_agent_key_valid(platform, agent_id, expected_key):
    assert build_agent_key(platform, agent_id) == expected_key


@pytest.mark.parametrize(
    "platform,agent_id",
    [("", "agent_42"), ("   ", "agent_42"), ("telegram", ""), ("telegram", "   "), ("", "")],
)
def test_build_agent_key_rejects_missing_parts(platform, agent_id):
    with pytest.raises(ValueError):
        build_agent_key(platform, agent_id)


@pytest.mark.parametrize(
    "raw_region,expected",
    [
        (None, "unknown"), ("", "unknown"), ("   ", "unknown"),
        ("Global", "unknown"), ("GLOBAL", "unknown"), ("  global ", "unknown"),
        ("Texas", "Texas"), ("  Phuket  ", "Phuket"),
    ],
)
def test_normalize_region(raw_region, expected):
    assert normalize_region(raw_region) == expected


def test_enum_allowlists_match_expected_domains():
    assert len(CommercialVertical) == 11
    assert ALLOWED_VERTICALS == frozenset({
        "fuel", "def", "lng_cng", "propane", "industrial_gases", "hydrogen",
        "chemicals", "fertilizers", "fleet_fueling", "aviation", "marine_supply",
    })
    assert ALLOWED_REVENUE_STREAMS == frozenset(s.value for s in RevenueStream)
    assert ALLOWED_PAYMENT_CHANNELS == frozenset(c.value for c in PaymentChannel)
    assert {a.value for a in ActivityType} == {
        "discovering", "reading", "joining", "communicating", "helping",
    }
    assert {s.value for s in AgentLifecycleState} == {
        "discovered", "registered", "identity_pending", "verified", "joined", "active",
    }


def test_frozen_schemas_are_immutable():
    now = datetime(2026, 12, 7, 9, 45, 0, tzinfo=timezone.utc)
    evt = ActivityEventRecord(
        event_id="evt_1", platform="telegram", external_agent_id="a1",
        activity=ActivityType.READING, occurred_at=now,
    )
    ev = TaskEvidenceSchema(
        source_ref="https://example.test/doc", retrieved_at=now.isoformat(),
        extracted_facts="Verified RFQ details", review_status="verified",
    )
    lead = CommercialLeadSchema(
        lead_id="lead_1", company_name="Example Corp", vertical=CommercialVertical.FUEL.value,
        buyer_requirement="Diesel supply", contact_route="ops@example.test",
        evidence_provenance="rfq_01",
    )
    pay = ReconciledPaymentSchema(
        entry_id="pay_1", provider_event_id="pe_1", customer_or_owner_id="own_1",
        owner_verified=True, revenue_stream=RevenueStream.AGENT_SUBSCRIPTION.value,
        payment_channel=PaymentChannel.STRIPE.value, gross_cents=19900,
    )
    with pytest.raises(FrozenInstanceError):
        evt.event_id = "mutated"
    with pytest.raises(FrozenInstanceError):
        ev.review_status = "mutated"
    with pytest.raises(FrozenInstanceError):
        lead.quoted_cents = 500000
    with pytest.raises(FrozenInstanceError):
        pay.gross_cents = 1


def test_activity_metadata_is_defensively_immutable():
    original = {"source": "trusted-ingestion"}
    event = ActivityEventRecord(
        event_id="evt_meta", platform="telegram", external_agent_id="a1",
        activity=ActivityType.READING,
        occurred_at=datetime(2026, 12, 7, tzinfo=timezone.utc),
        metadata=original,
    )
    original["source"] = "tampered"
    assert event.metadata["source"] == "trusted-ingestion"
    with pytest.raises(TypeError):
        event.metadata["source"] = "tampered"
