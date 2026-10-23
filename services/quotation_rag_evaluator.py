"""
Quotation RAG Evaluator & Synthetic Data Generator
==================================================
Generates authentic commercial quotation data, titles, and reference codes,
and evaluates audit trail integrity across multi-state quotation lifecycles.
"""

import uuid
import random
from typing import Dict, Any, List

SG_PROJECT_SCOPES = [
    "HVAC & Cleanroom Annual Preventive Maintenance Agreement",
    "Commercial Facility Fire Safety & Sprinkler System Overhaul",
    "Smart IoT Energy Monitoring & Building Automation Upgrade",
    "Data Centre Precision Cooling Infrastructure Contract",
    "Industrial Chiller Replacement & Piping Works Agreement",
    "Water Filtration & Purification Maintenance Contract Q4",
    "Office Tower Security Access Control & CCTV Modernization"
]


class QuotationRAGEvaluator:
    """Generates synthetic Singapore commercial quotation payloads and evaluates audit trails."""

    def __init__(self):
        pass

    def generate_quotation(self, prefix: str = "SG_AMC") -> Dict[str, Any]:
        """Generates authentic commercial quotation data."""
        uid = uuid.uuid4().hex[:6].upper()
        scope = random.choice(SG_PROJECT_SCOPES)
        title = f"{prefix}_{uid} {scope}"
        ref_no = f"REF-SG-{random.randint(1000, 9999)}"
        po_no = f"PO-{random.randint(202400, 202499)}"

        return {
            "title": title[:140],
            "reference_no": ref_no,
            "po_number": po_no,
            "description": f"Comprehensive maintenance agreement {title} executed under Singapore commercial standards.",
            "remarks": "Standard payment terms 30 days upon invoicing. Tax invoice will be issued upon delivery."
        }

    def generate_quotation_update(self, current_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generates an update payload for an existing quotation."""
        uid = uuid.uuid4().hex[:4].upper()
        return {
            "title": f"{current_data.get('title', 'Quotation')}_REVISED",
            "reference_no": f"REF-REV-{uid}",
            "description": f"Revised scope of works approved by client representative {uid}."
        }

    def evaluate_audit_log(self, logs: List[str], expected_action: str) -> Dict[str, Any]:
        """Validates that history logs capture the expected lifecycle action."""
        action_lower = expected_action.lower()
        matched_logs = []
        for log in logs:
            if action_lower in log.lower():
                matched_logs.append(log)

        return {
            "passed": len(matched_logs) > 0,
            "matched_count": len(matched_logs),
            "matched_entries": matched_logs
        }

