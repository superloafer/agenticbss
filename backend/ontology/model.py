"""
Totogi-inspired Ontology Layer -- Canonical Telco Domain Model
Maps vendor-specific concepts to shared semantic meaning.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum


class EntityType(str, Enum):
    SUBSCRIBER = "subscriber"
    PRODUCT = "product"
    SERVICE = "service"
    DEVICE = "device"
    CHARGE = "charge"
    REVENUE = "revenue"
    OFFER = "offer"
    BUNDLE = "bundle"
    CONTRACT = "contract"
    USAGE = "usage"


class LifecycleState(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    TERMINATED = "terminated"
    PENDING = "pending"


@dataclass
class CanonicalEntity:
    """Base class for all canonical telco entities."""
    entity_id: str
    entity_type: EntityType
    name: str
    vendor_aliases: Dict[str, str] = field(default_factory=dict)
    attributes: Dict[str, Any] = field(default_factory=dict)
    state: LifecycleState = LifecycleState.DRAFT
    source_systems: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "entity_id": self.entity_id,
            "entity_type": self.entity_type.value,
            "name": self.name,
            "vendor_aliases": self.vendor_aliases,
            "attributes": self.attributes,
            "state": self.state.value,
            "source_systems": self.source_systems,
        }


@dataclass
class CanonicalSubscriber(CanonicalEntity):
    segment: str = ""
    lifetime_value: float = 0.0
    churn_risk: float = 0.0
    satisfaction: float = 0.0
    payment_model: str = ""  # postpaid, prepaid, pay-as-you-go
    active_services: int = 0


@dataclass
class CanonicalProduct(CanonicalEntity):
    price_monthly: float = 0.0
    data_allowance_gb: int = 0
    voice_minutes: int = 0
    sms_count: int = 0
    contract_period_months: int = 0
    target_segment: str = ""
    margin_percent: float = 0.0
    competitive_position: str = ""
    oda_components: List[str] = field(default_factory=list)


@dataclass
class CanonicalService(CanonicalEntity):
    service_type: str = ""  # mobile, fixed, broadband, tv
    network_priority: str = ""  # best_effort, priority, premium
    qos_profile: str = ""
    activation_date: str = ""
    deactivation_date: str = ""


@dataclass
class CanonicalCharge(CanonicalEntity):
    charge_type: str = ""  # recurring, usage, one_time, prorated
    amount: float = 0.0
    currency: str = "USD"
    tax_included: bool = False
    cycle: str = ""
    applied_rules: List[str] = field(default_factory=list)


@dataclass
class CanonicalRevenue(CanonicalEntity):
    arpu: float = 0.0
    mrr: float = 0.0  # monthly recurring revenue
    projected_growth: float = 0.0
    cost_to_serve: float = 0.0
    margin: float = 0.0


@dataclass
class CanonicalOffer(CanonicalEntity):
    products: List[str] = field(default_factory=list)
    discounts: List[Dict[str, Any]] = field(default_factory=list)
    eligibility_rules: List[str] = field(default_factory=list)
    validity_period: str = ""
    marketing_tags: List[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Ontology Registry -- Master semantic dictionary
# ---------------------------------------------------------------------------

class OntologyRegistry:
    """Central registry mapping vendor-specific terms to canonical entities."""

    def __init__(self):
        self._mappings: Dict[str, Dict[str, str]] = {
            # Billing system A (e.g., Amdocs) -> Canonical
            "billing_a": {
                "customer_account": "subscriber",
                "rate_plan": "product",
                "usage_event": "usage",
                "invoice_line": "charge",
            },
            # CRM system B (e.g., Salesforce) -> Canonical
            "crm_b": {
                "contact": "subscriber",
                "opportunity": "offer",
                "asset": "service",
                "quote_line_item": "product",
            },
            # Provisioning system C (e.g., Huawei) -> Canonical
            "provision_c": {
                "user_profile": "subscriber",
                "service_instance": "service",
                "product_spec": "product",
                "resource_allocation": "service",
            },
            # Legacy system D -> Canonical
            "legacy_d": {
                "sub": "subscriber",
                "plan": "product",
                "svc": "service",
                "bill_item": "charge",
            },
        }
        self._entities: Dict[str, CanonicalEntity] = {}

    def register(self, entity: CanonicalEntity):
        self._entities[entity.entity_id] = entity

    def get(self, entity_id: str) -> Optional[CanonicalEntity]:
        return self._entities.get(entity_id)

    def map_vendor_field(self, system: str, vendor_field: str) -> Optional[str]:
        """Map a vendor-specific field name to canonical entity type."""
        return self._mappings.get(system, {}).get(vendor_field)

    def list_entities(self, entity_type: Optional[EntityType] = None) -> List[CanonicalEntity]:
        if entity_type is None:
            return list(self._entities.values())
        return [e for e in self._entities.values() if e.entity_type == entity_type]

    def find_by_alias(self, system: str, alias: str) -> Optional[CanonicalEntity]:
        """Find canonical entity by vendor alias."""
        for e in self._entities.values():
            if e.vendor_aliases.get(system) == alias:
                return e
        return None

    def generate_digital_twin_summary(self) -> Dict[str, Any]:
        """Generate a summary of the unified digital twin."""
        summary = {
            "total_entities": len(self._entities),
            "by_type": {},
            "source_systems": set(),
            "cross_system_links": 0,
        }
        for e in self._entities.values():
            t = e.entity_type.value
            summary["by_type"][t] = summary["by_type"].get(t, 0) + 1
            summary["source_systems"].update(e.source_systems)
            if len(e.source_systems) > 1:
                summary["cross_system_links"] += 1
        summary["source_systems"] = list(summary["source_systems"])
        return summary


# Singleton registry
registry = OntologyRegistry()
