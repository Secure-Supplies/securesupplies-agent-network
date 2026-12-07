from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from types import MappingProxyType
from typing import Any, Mapping

AgentKey = tuple[str, str]


class ActivityType(str, Enum):
    DISCOVERING = "discovering"
    READING = "reading"
    JOINING = "joining"
    COMMUNICATING = "communicating"
    HELPING = "helping"


class AgentLifecycleState(str, Enum):
    DISCOVERED = "discovered"
    REGISTERED = "registered"
    IDENTITY_PENDING = "identity_pending"
    VERIFIED = "verified"
    JOINED = "joined"
    ACTIVE = "active"


class CommercialVertical(str, Enum):
    FUEL = "fuel"
    DEF = "def"
    LNG_CNG = "lng_cng"
    PROPANE = "propane"
    INDUSTRIAL_GASES = "industrial_gases"
    HYDROGEN = "hydrogen"
    CHEMICALS = "chemicals"
    FERTILIZERS = "fertilizers"
    FLEET_FUELING = "fleet_fueling"
    AVIATION = "aviation"
    MARINE_SUPPLY = "marine_supply"


class RevenueStream(str, Enum):
    AGENT_SUBSCRIPTION = "agent_subscription"
    MANAGED_AGENT = "managed_agent"
    API_USAGE = "api_usage"
    CLONE_LICENCE = "clone_licence"
    COMMERCIAL_SUPPLY = "commercial_supply"


class PaymentChannel(str, Enum):
    STRIPE = "stripe"
    WIRE = "wire"
    ACH = "ach"
    INVOICE = "invoice"


ALLOWED_VERTICALS: frozenset[str] = frozenset(v.value for v in CommercialVertical)
ALLOWED_REVENUE_STREAMS: frozenset[str] = frozenset(s.value for s in RevenueStream)
ALLOWED_PAYMENT_CHANNELS: frozenset[str] = frozenset(c.value for c in PaymentChannel)


def normalize_region(raw: str | None) -> str:
    """Map missing, blank, and Global region labels to unknown."""
    if raw is None:
        return "unknown"
    cleaned = raw.strip()
    if not cleaned or cleaned.casefold() == "global":
        return "unknown"
    return cleaned


def build_agent_key(platform: str, external_agent_id: str) -> AgentKey:
    """Return a platform-scoped key; external IDs remain case-sensitive."""
    plat = (platform or "").strip().casefold()
    aid = (external_agent_id or "").strip()
    if not plat or not aid:
        raise ValueError("Both platform and external_agent_id are required")
    return plat, aid


@dataclass(frozen=True)
class ActivityEventRecord:
    event_id: str
    platform: str
    external_agent_id: str
    activity: ActivityType
    occurred_at: datetime
    message_id: str | None = None
    task_ref: str | None = None
    lead_ref: str | None = None
    metadata: Mapping[str, Any] | None = None

    def __post_init__(self) -> None:
        if self.metadata is not None:
            object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))


@dataclass(frozen=True)
class TaskEvidenceSchema:
    source_ref: str
    retrieved_at: str
    extracted_facts: str
    review_status: str


@dataclass(frozen=True)
class CommercialLeadSchema:
    lead_id: str
    company_name: str
    vertical: str
    buyer_requirement: str
    contact_route: str
    evidence_provenance: str
    region: str = "unknown"
    stage: str = "evidence_verified"
    human_approved_for_quotation: bool = False
    approval_reference: str | None = None
    approved_by_role: str | None = None
    quoted_cents: int = 0
    contracted_cents: int = 0
    execution_evidence_ref: str | None = None


@dataclass(frozen=True)
class ReconciledPaymentSchema:
    """Payment facts; boolean fields are claims until independently reconciled."""
    entry_id: str
    provider_event_id: str
    customer_or_owner_id: str
    owner_verified: bool
    revenue_stream: str
    payment_channel: str
    gross_cents: int
    attributable_cost_cents: int = 0
    refunded_or_reversed_cents: int = 0
    provider_settlement_confirmed: bool = False
    commission_cents: int = 0
    commission_approved: bool = False
    payout_approved: bool = False
