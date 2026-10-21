"""
Supplier RAG Evaluator & Knowledge Service
==========================================
Provides:
1. RAG Knowledge Base indexing Supplier business rules, validation constraints, and relational dependencies.
2. Synthetic Singapore Supplier Data Generator (Commercial & Industrial profiles).
3. Update Generator with Singapore formatting.
4. Activity Log & Audit Trail Integrity Verifier.
"""

import uuid
import random
from typing import Dict, Any, List
from config.settings import settings


class SupplierRAGEvaluator:
    """Knowledge base, synthetic data generator, and assertion oracle for Supplier CRUD."""

    BUSINESS_RULES = {
        "mandatory_fields": [
            "company_name",
            "display_name",
            "category",
            "email",
            "phone",
            "address"
        ],
        "relational_dependencies": {
            "products": "Suppliers linked to Products & Services cannot be deleted without blocking or cascading warnings.",
            "purchase_orders": "Suppliers with linked Purchase Orders must preserve transactional history.",
            "contacts": "Supplier must retain designated contact persons.",
            "address": "Supplier company address cascades to purchase orders and deliveries."
        },
        "status_workflow": {
            "active": "Can be assigned to new products, purchase orders, and stock receipts.",
            "inactive": "Filtered out from active lists; cannot be assigned new purchase transactions."
        }
    }

    SINGAPORE_LOCALITIES = [
        {"area": "Tuas Industrial Estate", "street": "Tuas South Ave 3", "postal_prefix": "637"},
        {"area": "Jurong Industrial Hub", "street": "Jurong Port Road", "postal_prefix": "619"},
        {"area": "Changi Business Park", "street": "Changi South Ave 2", "postal_prefix": "486"},
        {"area": "Kallang Industrial Basin", "street": "Kallang Way 4", "postal_prefix": "349"},
        {"area": "Woodlands Spectrum", "street": "Woodlands Industrial Park E1", "postal_prefix": "757"}
    ]

    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self.gemini_key = settings.GEMINI_API_KEY
        self.azure_key = settings.AZURE_OPENAI_API_KEY
        self.openai_key = settings.OPENAI_API_KEY

    def generate_supplier(self, prefix: str = "SG_SUPP") -> Dict[str, Any]:
        """Generates a complete full-field Supplier payload adhering to Singapore commercial standards."""
        uid = uuid.uuid4().hex[:6].upper()
        phone_suffix = "".join([str(random.randint(0, 9)) for _ in range(6)])
        fax_suffix = "".join([str(random.randint(0, 9)) for _ in range(6)])
        loc = random.choice(self.SINGAPORE_LOCALITIES)
        postal = f"{loc['postal_prefix']}{random.randint(100, 999)}"

        uen_suffix = random.choice(["M", "G", "R", "W", "K"])
        uen = f"2024{random.randint(10000, 99999)}{uen_suffix}"

        first = "Alexander"
        last = f"Director_{uid}"
        disp_name = f"{prefix}_{uid}"
        comp_name = f"{prefix}_{uid} Pte Ltd"

        return {
            "salutation": "Mr.",
            "first_name": first,
            "last_name": last,
            "company_name": comp_name,
            "display_name": disp_name,
            "uen": uen,
            "email": f"supp_{uid.lower()}@autotest-fsm.com",
            "website": f"https://www.{disp_name.lower().replace('_', '-')}.sg",
            "phone": f"81{phone_suffix}",
            "fax": f"61{fax_suffix}",
            "category": "Option A",
            "remark": f"Approved Singapore Tier-1 supplier for {disp_name}.",
            "address": {
                "unit_no": f"#{random.randint(1, 15):02d}-{random.randint(1, 99):02d}",
                "street": f"{random.randint(10, 500)} {loc['street']}",
                "address_line2": f"Logistics Hub #{uid[:2]}",
                "postal_code": postal,
                "country": "Singapore"
            }
        }

    def generate_supplier_update(self, current: Dict[str, Any]) -> Dict[str, Any]:
        """Generates realistic delta updates for an existing Supplier."""
        uid = uuid.uuid4().hex[:6].upper()
        phone_suffix = "".join([str(random.randint(0, 9)) for _ in range(6)])
        fax_suffix = "".join([str(random.randint(0, 9)) for _ in range(6)])

        return {
            "company_name": f"{current['company_name']} International",
            "display_name": f"{current['display_name']}_UPD",
            "email": f"updated_{uid.lower()}@autotest-fsm.com",
            "phone": f"87{phone_suffix}",
            "fax": f"67{fax_suffix}",
            "website": f"https://www.updated-{uid.lower()}.sg",
            "remark": f"Verified ISO 9001 certified supplier {uid}."
        }

    def evaluate_audit_log(self, log_entries: List[str], expected_action: str) -> Dict[str, Any]:
        """Validates that Supplier History tab logs the expected lifecycle action."""
        expected_lower = expected_action.lower()
        matched = False
        matching_entry = ""

        for entry in log_entries:
            if expected_lower in entry.lower():
                matched = True
                matching_entry = entry
                break

        return {
            "passed": matched,
            "expected_action": expected_action,
            "found_entry": matching_entry,
            "total_entries": len(log_entries),
            "evaluator": "Audit Trail Log Verifier"
        }

