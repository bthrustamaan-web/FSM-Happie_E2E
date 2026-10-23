"""
Site / Property RAG Evaluator & Synthetic Data Generator
========================================================
Generates authentic Singapore site location and commercial property data,
evaluates audit trail integrity, and cross-references multi-site relational rules.
"""

import uuid
import random
from typing import Dict, Any, List

SG_FACILITIES = [
    {"name": "Marina Bay Financial Centre", "street": "8 Marina Boulevard", "postal": "018981", "zone": "Central Region"},
    {"name": "International Plaza Logistics Hub", "street": "10 Anson Road", "postal": "079903", "zone": "Central Region"},
    {"name": "Changi Business Park Centre", "street": "1 Changi Business Park Crescent", "postal": "486025", "zone": "East Region"},
    {"name": "Mapletree Industrial City", "street": "80 Alexandra Road", "postal": "119962", "zone": "South Region"},
    {"name": "Jurong Innovation Hub", "street": "25 Jurong Port Road", "postal": "619098", "zone": "West Region"},
    {"name": "Tampines Logistics Centre", "street": "15 Tampines Industrial Avenue 5", "postal": "528760", "zone": "East Region"},
    {"name": "Woodlands Industrial Techpark", "street": "20 Woodlands Link", "postal": "738733", "zone": "North Region"}
]


class SiteRAGEvaluator:
    """Generates synthetic Singapore commercial sites and evaluates audit trails."""

    def __init__(self):
        pass

    def generate_site(self, prefix: str = "SG_FACILITY") -> Dict[str, Any]:
        """Generates authentic Singapore commercial site location data."""
        uid = uuid.uuid4().hex[:6].upper()
        facility = random.choice(SG_FACILITIES)
        unit_no = f"#{random.randint(1, 20):02d}-{random.randint(1, 88):02d}"

        site_name = f"{prefix}_{uid} {facility['name'].split()[0]}"
        return {
            "site_name": site_name,
            "unit_no": unit_no,
            "street": facility["street"],
            "address_line1": facility["street"],
            "address_line2": f"Tower {random.choice(['A', 'B', 'C'])} #{uid[:2]}",
            "postal_code": facility["postal"],
            "country": "Singapore",
            "zone": facility["zone"],
            "remarks": f"Operational site for {prefix}_{uid} (UEN valid Commercial Zone)."
        }

    def generate_site_update(self, current_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generates an update payload for an existing site location."""
        uid = uuid.uuid4().hex[:4].upper()
        new_unit = f"#{random.randint(21, 35):02d}-{random.randint(1, 50):02d}"
        return {
            "site_name": f"{current_data.get('site_name', 'Site')}_UPD",
            "unit_no": new_unit,
            "address_line1": current_data.get("address_line1", "10 Anson Road"),
            "remarks": f"Updated site particulars verified by QA Audit {uid}."
        }

    def evaluate_audit_log(self, logs: List[str], expected_action: str) -> Dict[str, Any]:
        """Validates that history logs capture the expected action."""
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

