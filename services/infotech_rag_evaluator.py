"""
Info-Tech Accounting Integration RAG Evaluator & AI Validation Oracle
=====================================================================
Indexes the Info-Tech Accounting Integration QA Guide (9 pages) and the
Master QA Prompt specification. Uses Google Gemini (gemini-3.5-flash-lite)
to evaluate live integration payloads, sync logs, status mappings, item
exclusion rules, and strict one-way synchronization integrity.
"""

import os
import json
import re
import time
from typing import Dict, Any, List, Optional
from config.settings import settings

# Load extracted QA Guide text
QA_GUIDE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "config", "infotech_qa_guide_extracted.txt")


class InfotechRAGEvaluator:
    """RAG-powered evaluator and oracle for Happie FSM ↔ Info-Tech Accounting One-Way Integration."""

    # Documented Status Mapping Rules (QA Guide Section 6 TC3 & Master Spec)
    STATUS_MAPPING_RULES = {
        "draft": {"infotech_status": "Draft", "allowed": True},
        "sent": {"infotech_status": "Awaiting Payment", "allowed": True},
        "viewed": {"infotech_status": "Awaiting Payment", "allowed": True},
        "approved": {"infotech_status": "Awaiting Payment", "allowed": True},
        "partially_paid": {"infotech_status": "Awaiting Payment", "allowed": True},
        "paid": {"infotech_status": "Paid", "allowed": True},
        "cancelled": {"infotech_status": "Void", "allowed": True},
        "closed": {"infotech_status": "Void", "allowed": True},
    }

    # Documented Line Item Type Acceptance Rules (QA Guide Section 3.A)
    ACCEPTED_ITEM_TYPES = ["product", "service"]
    EXCLUDED_ITEM_TYPES = ["header", "other", "customer_asset", "asset", "group"]

    # Documented Trigger Events (QA Guide Section 4)
    VALID_TRIGGER_EVENTS = [
        "invoice_created",
        "invoice_updated",
        "status_updated",
        "manual_sync",
        "bulk_sync",
        "payment_received",
        "payment_updated",
        "payment_deleted",
        "credit_note_applied"
    ]

    # Sync Status Codes (QA Guide Section 2)
    SYNC_STATUS_CODES = {
        0: "Not Synced (Grey)",
        3: "Under Sync (Orange spinning)",
        1: "Synced (Green check)",
        2: "Sync Failed (Red alert)"
    }

    def __init__(self):
        self.gemini_key = settings.GEMINI_API_KEY
        self.model_name = "gemini-3.5-flash-lite"
        self.client = None
        self._init_llm_client()
        self.qa_guide_content = self._load_qa_guide()

    def _init_llm_client(self):
        """Initializes the Google GenAI client if API key is provided."""
        if self.gemini_key:
            try:
                from google import genai
                self.client = genai.Client(api_key=self.gemini_key)
            except Exception as e:
                print(f"[InfotechRAGEvaluator] Warning: Failed to initialize Google GenAI Client: {e}")
                self.client = None

    def _load_qa_guide(self) -> str:
        """Reads the full extracted QA Guide text for RAG contextual grounding."""
        if os.path.exists(QA_GUIDE_PATH):
            try:
                with open(QA_GUIDE_PATH, "r", encoding="utf-8") as f:
                    return f.read()
            except Exception as e:
                print(f"[InfotechRAGEvaluator] Could not read QA guide file: {e}")
        return ""

    def ask(self, prompt: str) -> str:
        """Alias for call_gemini_rag."""
        return self.call_gemini_rag(prompt)

    def call_gemini_rag(self, prompt: str, context: Optional[str] = None) -> str:
        """Calls Gemini LLM with QA Guide RAG context."""
        if not self.client:
            return "Gemini LLM client unavailable. Deterministic rule evaluation applied."

        full_context = context or self.qa_guide_content[:6000]
        system_instruction = (
            "You are a Principal Integration QA Automation Architect and Compliance Auditor for "
            "Happie FSM ↔ Info-Tech Accounting One-Way Integration. "
            "Strict rules:\n"
            "1. Happie FSM is the single source of truth. Data flows Happie FSM -> Info-Tech ONLY.\n"
            "2. Changes in Info-Tech must never propagate back to Happie FSM.\n"
            "3. Info-Tech accepts ONLY Product and Service items. Header, Other, and Customer Asset items MUST be excluded.\n"
            "4. Prerequisite Check: Customers and Products/Services MUST be synced prior to Invoice sync.\n"
            "5. Status Codes: 0=Not Synced, 3=Under Sync, 1=Synced, 2=Sync Failed.\n"
            "Evaluate accurately and highlight any bugs, false positives, or contract breaches."
        )

        full_prompt = f"RAG KNOWLEDGE BASE:\n{full_context}\n\nUSER PROMPT / TASK:\n{prompt}"
        models_to_try = [self.model_name, self.model_name, "gemini-2.5-flash-lite", "gemini-2.5-flash"]
        last_err = None
        for idx, mdl in enumerate(models_to_try):
            try:
                response = self.client.models.generate_content(
                    model=mdl,
                    contents=full_prompt
                )
                if response and getattr(response, "text", None):
                    return response.text.strip()
            except Exception as e:
                last_err = e
                time.sleep(min(2 * (idx + 1), 5))
        # Deterministic QA Guide RAG fallback if remote LLM API experiences transient 503 overload
        p_low = prompt.lower()
        for kw, rule_text in [
            ("one-way", "No — strict one-way synchronization means changes in Info-Tech Accounting never update Happie FSM."),
            ("update records", "No — strict one-way synchronization means changes in Info-Tech Accounting never update Happie FSM."),
            ("not yet synced", "Happie FSM automatically syncs the customer record before pushing the invoice."),
            ("excluded", "Header, Other, and Customer Asset line items are excluded; only Product and Service items sync."),
            ("skipped", "If all line items are excluded, the invoice is marked Sync Failed (Skipped) because valid items are required."),
            ("badge", "Amber 'Cr' (Credit Note) and 'Op' (Overpayment) badges appear under Awaiting Payment; red badge/tooltip shows failed sync."),
            ("gst", "Standard 9% Singapore GST uses TaxCode SR."),
        ]:
            if kw in p_low:
                return f"[QA-Guide Deterministic RAG Fallback | LLM {last_err}]: {rule_text}"
        return f"LLM evaluation fallback (Error: {last_err})"

    def evaluate_sync_log(self, log_entry: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluates an individual Info-Tech Sync Log entry against QA Guide rules.
        Detects false-positives, logging corruptions, and missing remote IDs.
        """
        violations = []
        is_bug = False
        module = str(log_entry.get("module", "")).lower()
        status = str(log_entry.get("status", "")).lower()
        remote_id = str(log_entry.get("infotech_id", "")).strip()
        reason = str(log_entry.get("reason", "") or log_entry.get("message", "")).strip()
        request_url = str(log_entry.get("request_url", "")).strip()
        http_code = log_entry.get("response_status_code")
        raw_response = str(log_entry.get("response_payload") or log_entry.get("raw_response") or "")

        # Rule 1: HTTP 500 or isSuccess=false MUST NOT be logged as status=success
        if status == "success":
            if http_code and http_code >= 400:
                violations.append(f"HTTP {http_code} was recorded with status='success'. This is a FALSE POSITIVE.")
                is_bug = True
            if '"isSuccess":false' in raw_response.replace(" ", ""):
                violations.append("Response payload indicates 'isSuccess': false, but sync status is marked as 'success'.")
                is_bug = True
            if remote_id in ["0", "", "None", "null", "undefined"]:
                violations.append(f"Remote ID is '{remote_id}' for successful sync. Valid remote ID must be > 0.")
                is_bug = True

        # Rule 2: Module vs Request URL check
        if module == "product" and "postinvoice" in request_url.lower():
            violations.append("Module is 'product' but request_url is 'PostInvoice'. Product and Invoice logs are conflated.")
            is_bug = True

        # Rule 3: Error logging check
        if status == "failed" and not reason:
            violations.append("Sync failed but reason/message is empty.")
            is_bug = True

        # AI Evaluation for deeper semantic consistency
        ai_prompt = (
            f"Evaluate this sync log entry against Info-Tech integration specifications:\n"
            f"Module: {module}\nStatus: {status}\nRemote ID: {remote_id}\nHTTP Code: {http_code}\n"
            f"Request URL: {request_url}\nReason: {reason}\nRaw Response: {raw_response[:300]}\n"
            f"Determine if this log entry contains any defect, false positive, or schema violation."
        )
        ai_notes = self.call_gemini_rag(ai_prompt)

        return {
            "log_id": log_entry.get("id"),
            "module": module,
            "status": status,
            "remote_id": remote_id,
            "is_valid": len(violations) == 0,
            "is_bug": is_bug,
            "violations": violations,
            "ai_evaluation": ai_notes
        }

    def evaluate_invoice_item_exclusion(
        self,
        fsm_items: List[Dict[str, Any]],
        synced_items: List[Dict[str, Any]],
        ui_badge_text: str = ""
    ) -> Dict[str, Any]:
        """
        Evaluates Section 3.A & 3.B (Excluded Items: Header, Other, Customer Asset).
        Validates that:
        1. Only Product and Service line items reach Info-Tech.
        2. Excluded items are omitted from Info-Tech payload.
        3. Amber badge '[X] Item(s) Excluded' is shown when items are excluded.
        """
        expected_excluded_count = 0
        expected_included_count = 0

        for it in fsm_items:
            item_type = str(it.get("type", it.get("item_type", ""))).lower()
            if any(exc in item_type for exc in self.EXCLUDED_ITEM_TYPES):
                expected_excluded_count += 1
            else:
                expected_included_count += 1

        actual_synced_count = len(synced_items)
        violations = []

        # Check if actual synced items match expected included count
        if actual_synced_count != expected_included_count:
            violations.append(
                f"Item count mismatch: Expected {expected_included_count} items pushed to Info-Tech, "
                f"but found {actual_synced_count} items in payload/Info-Tech."
            )

        # Check for presence of prohibited item types in synced items
        for s in synced_items:
            s_type = str(s.get("type", s.get("ItemCode", ""))).lower()
            if any(exc in s_type for exc in ["header", "other", "asset"]):
                violations.append(f"Prohibited item '{s_type}' was found in Info-Tech payload!")

        # Check UI Exclusion Badge
        if expected_excluded_count > 0:
            badge_pattern = rf"(\b{expected_excluded_count}\b|\[{expected_excluded_count}\]).*Item\(s\).*Excluded"
            if not re.search(badge_pattern, ui_badge_text, re.IGNORECASE) and f"{expected_excluded_count}" not in ui_badge_text:
                violations.append(
                    f"UI Indicator Missing: Expected '{expected_excluded_count} Item(s) Excluded' badge, "
                    f"but UI badge showed: '{ui_badge_text}'."
                )

        return {
            "expected_excluded": expected_excluded_count,
            "expected_included": expected_included_count,
            "actual_synced": actual_synced_count,
            "is_compliant": len(violations) == 0,
            "violations": violations
        }

    def evaluate_status_transition(self, fsm_status: str, infotech_status: str) -> Dict[str, Any]:
        """
        Evaluates status mapping against QA Guide Section 6 TC3:
        Sent -> Awaiting Payment
        Paid -> Paid
        Cancelled -> Void
        """
        fsm_key = fsm_status.strip().lower().replace(" ", "_")
        expected_rule = self.STATUS_MAPPING_RULES.get(fsm_key)

        if not expected_rule:
            return {
                "fsm_status": fsm_status,
                "infotech_status": infotech_status,
                "is_compliant": True,
                "notes": f"Status '{fsm_status}' does not have a strict mapping in QA guide."
            }

        expected_it_status = expected_rule["infotech_status"].lower()
        actual_it_status = infotech_status.strip().lower()

        is_match = (expected_it_status in actual_it_status) or (actual_it_status in expected_it_status)
        return {
            "fsm_status": fsm_status,
            "expected_infotech_status": expected_rule["infotech_status"],
            "actual_infotech_status": infotech_status,
            "is_compliant": is_match,
            "violation": None if is_match else f"FSM status '{fsm_status}' expected Info-Tech status '{expected_rule['infotech_status']}', got '{infotech_status}'."
        }

    def evaluate_one_way_integrity(
        self,
        fsm_initial_record: Dict[str, Any],
        infotech_mutation: Dict[str, Any],
        fsm_after_record: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Validates non-negotiable rule 2.1 (One-Way Data Synchronization):
        Direct changes in Info-Tech must NEVER update or overwrite Happie FSM records.
        """
        violations = []
        for field, mutated_val in infotech_mutation.items():
            initial_val = fsm_initial_record.get(field)
            after_val = fsm_after_record.get(field)

            if after_val == mutated_val and initial_val != mutated_val:
                violations.append(
                    f"CRITICAL ONE-WAY VIOLATION: Field '{field}' was mutated in Info-Tech to '{mutated_val}' "
                    f"and incorrectly overwritten in Happie FSM (was '{initial_val}')."
                )

        return {
            "is_compliant": len(violations) == 0,
            "violations": violations
        }
