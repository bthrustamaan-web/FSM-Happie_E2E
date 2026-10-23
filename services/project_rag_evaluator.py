"""
Project RAG Evaluator & Payload Generator Module
================================================
Generates authentic Singapore commercial engineering project parameters,
status transitions, updates, and evaluates audit trail fidelity.
"""

import uuid
import random
from typing import Dict, Any, List

SG_PROJECT_SCOPES = [
    {
        "title": "Changi Business Park Chiller Retrofit",
        "description": "Turnkey replacement of centrifugal chillers with high-efficiency magnetic bearing compressors and NEA compliance.",
        "value": 48500,
        "budget": 32000
    },
    {
        "title": "Jurong Cleanroom Air Balancing Project",
        "description": "ISO Class 5 cleanroom refurbishment including differential pressure calibration and HEPA filter bank renewal.",
        "value": 36000,
        "budget": 24500
    },
    {
        "title": "Tampines Logistics Hub Fire Alarm & BMS",
        "description": "Supply, installation, and statutory SCDF testing of addressable fire alarm panels and automated building telemetry.",
        "value": 29000,
        "budget": 18200
    },
    {
        "title": "Tuas South Switchboard Servicing",
        "description": "Annual high-voltage 22kV switchgear servicing, partial discharge testing, and EMA licensing verification.",
        "value": 52000,
        "budget": 35000
    },
    {
        "title": "One-North Precision Cooling Retrofit",
        "description": "Retrofit of precision CRAH units with EC fans, environmental monitoring sensors, and chilled water balancing.",
        "value": 41500,
        "budget": 27000
    }
]

SG_HOLD_REMARKS = [
    "Awaiting client site safety briefing and BCA permit clearance.",
    "Temporary suspension requested by main contractor.",
    "On hold pending delivery of specialized chiller components."
]


class ProjectRAGEvaluator:
    """Generates authentic commercial project test data and evaluates lifecycle fidelity."""

    def __init__(self):
        pass

    def generate_project_payload(self, prefix: str = "SG_ENGINEERING_PRJ") -> Dict[str, Any]:
        """Generates realistic Singapore commercial engineering project parameters (all descriptions < 180 chars)."""
        uid = uuid.uuid4().hex[:6].upper()
        template = random.choice(SG_PROJECT_SCOPES)
        
        name = f"{prefix}_{uid} {template['title']}"
        ref_no = f"PRJ-REF-{random.randint(1000, 9999)}"
        po_no = f"PO-SG-{random.randint(202600, 202699)}"
        desc = template["description"][:180]
        
        return {
            "name": name[:120],
            "description": desc,
            "reference_no": ref_no,
            "po_number": po_no,
            "project_value": template["value"],
            "project_budget": template["budget"]
        }

    def generate_update_payload(self, original_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generates modified project fields strictly adhering to the 200-char description limit."""
        orig_name = original_data.get("name", "Project")
        updated_name = f"{orig_name} (Phase 1 Refined)"
        updated_ref = f"UPD-{random.randint(100, 999)}"
        orig_budget = int(original_data.get("project_budget", 20000))
        updated_budget = orig_budget + 5000
        
        orig_desc = original_data.get("description", "Commercial engineering scope.")
        updated_desc = f"{orig_desc[:120]} (Updated Scope)"[:180]
        
        return {
            "name": updated_name[:120],
            "reference_no": updated_ref,
            "project_budget": updated_budget,
            "description": updated_desc
        }

    def get_hold_remark(self) -> str:
        """Returns realistic hold remark for state transition."""
        return random.choice(SG_HOLD_REMARKS)

    def evaluate_audit_trail(self, history_entries: List[Dict[str, str]], expected_events: List[str]) -> Dict[str, Any]:
        """
        Validates whether expected lifecycle events are captured in the project history audit trail.
        Matches both spaced and underscore notation (e.g. 'in_progress' and 'in progress').
        """
        raw_combined = " ".join([e.get("raw", "") for e in history_entries]).lower()
        results = {}
        all_passed = True

        for event in expected_events:
            ev_lower = event.lower()
            ev_spaced = ev_lower.replace("_", " ")
            ev_underscored = ev_lower.replace(" ", "_")
            found = (ev_lower in raw_combined) or (ev_spaced in raw_combined) or (ev_underscored in raw_combined)
            results[event] = found
            if not found:
                all_passed = False

        return {
            "all_passed": all_passed,
            "results": results,
            "total_entries": len(history_entries)
        }
