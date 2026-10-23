"""
Invoice RAG Evaluator & Payload Generator Module
================================================
Generates authentic Singapore commercial invoice parameters, payment payloads,
credit note return allocations, and validates audit trail entries.
"""

import uuid
import random
from typing import Dict, Any, List

SG_INVOICE_TERMS = [
    "COD",
    "Net 15",
    "Net 30",
    "Net 60"
]

SG_DELIVERY_METHODS = [
    "Standard Courier",
    "Onsite Delivery & Handover",
    "Express Logistics (Singapore)"
]

SG_PAYMENT_MODES = [
    "Bank Transfer",
    "Cash",
    "Cheque",
    "Credit Card",
    "Debit Card"
]

SG_INVOICE_SCOPES = [
    "Commercial Facility HVAC & Air Filtration Q4 Maintenance Billing",
    "Annual Preventive Cleanroom Servicing & Consumables Invoice",
    "Water Purification Industrial Unit Installation & Commissioning Fee",
    "Precision Cooling Overhaul & Preventive Care Final Settlement",
    "Fire Suppression System Calibration & Hydrostatic Testing Invoice"
]


class InvoiceRAGEvaluator:
    """Generates authentic commercial invoice test data and evaluates financial state transitions."""

    def __init__(self):
        pass

    def generate_invoice_payload(self, prefix: str = "SG_COMMERCIAL_INV") -> Dict[str, Any]:
        """Generates authentic Singapore invoice particulars."""
        uid = uuid.uuid4().hex[:6].upper()
        scope = random.choice(SG_INVOICE_SCOPES)
        title = f"{prefix}_{uid} {scope}"
        ref_no = f"INV-REF-{random.randint(1000, 9999)}"
        po_no = f"PO-{random.randint(202400, 202499)}"
        payment_due = random.choice(SG_INVOICE_TERMS)
        delivery_method = random.choice(SG_DELIVERY_METHODS)

        return {
            "title": title[:140],
            "reference_no": ref_no,
            "po_number": po_no,
            "payment_due": payment_due,
            "delivery_method": delivery_method,
            "description": f"Official Tax Invoice for {title} rendered in full compliance with Singapore GST Act.",
            "remarks": "Standard payment terms apply. Goods and services delivered to customer facility."
        }

    def generate_payment_payload(self, total_amount: float, phase: str = "partial") -> Dict[str, Any]:
        """
        Generates payment amount and details based on phase:
        - 'partial': ~40% of total amount
        - 'balance': remaining balance (~60%)
        - 'overpayment': additional $50.00
        """
        uid = uuid.uuid4().hex[:6].upper()
        mode = random.choice(SG_PAYMENT_MODES)

        if phase == "partial":
            amount = round(total_amount * 0.4, 2)
            if amount <= 0:
                amount = 100.00
            return {
                "phase": "partial",
                "amount": amount,
                "payment_mode": "Cash",
                "transaction_id": f"TXN-PART-{uid}",
                "note": f"Initial partial progress payment of ${amount:.2f} received via Cash."
            }
        elif phase == "balance":
            paid_so_far = round(total_amount * 0.4, 2)
            balance = round(total_amount - paid_so_far, 2)
            if balance <= 0:
                balance = 140.00
            return {
                "phase": "balance",
                "amount": balance,
                "payment_mode": "Bank Transfer",
                "transaction_id": f"TXN-BAL-{uid}",
                "note": f"Full settlement balance of ${balance:.2f} received via Bank Transfer."
            }
        elif phase == "overpayment":
            return {
                "phase": "overpayment",
                "amount": 50.00,
                "payment_mode": "Cash",
                "transaction_id": f"TXN-OVER-{uid}",
                "note": "Surplus prepayment allocated towards future service billing."
            }
        else:
            return {
                "phase": "full",
                "amount": total_amount,
                "payment_mode": mode,
                "transaction_id": f"TXN-FULL-{uid}",
                "note": f"Full payment of ${total_amount:.2f} received."
            }

    def generate_credit_note_payload(self, invoice_number: str) -> Dict[str, Any]:
        """Generates credit note return payload."""
        uid = uuid.uuid4().hex[:6].upper()
        return {
            "transaction_id": f"TXN-CN-{uid}",
            "note": f"Credit note issued for return of inventory line items on invoice {invoice_number}."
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

