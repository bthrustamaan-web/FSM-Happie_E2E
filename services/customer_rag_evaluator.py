"""
Customer RAG Evaluator & LLM Knowledge Service
=============================================
Provides:
1. RAG Knowledge Base indexing Customer business rules, validation constraints, and relational dependencies.
2. Synthetic Customer Data Generator for Company and Individual profiles.
3. LLM / Deterministic Semantic Toast & Assertion Oracle.
4. Activity Log & Audit Trail Integrity Verifier.
"""

import re
import json
import uuid
import random
from typing import Dict, Any, List, Optional
from config.settings import settings


class CustomerRAGEvaluator:
    """Knowledge base, synthetic data generator, and semantic assertion engine for Customer CRUD."""

    # Schema Knowledge Base (RAG Documents)
    BUSINESS_RULES = {
        "customer_types": ["Company", "Individual"],
        "mandatory_fields_company": [
            "company_name",
            "display_name",
            "category",
            "payment_terms",
            "email",
            "phone"
        ],
        "mandatory_fields_individual": [
            "first_name",
            "last_name",
            "display_name",
            "category",
            "payment_terms",
            "email",
            "phone"
        ],
        "relational_dependencies": {
            "quotations": "Customers with linked quotations cannot be deleted without blocking or cascading warnings.",
            "invoices": "Customers with linked invoices must preserve financial history; deletion is restricted.",
            "properties": "Customer properties/sites must cascade or be soft-deleted.",
            "contacts": "Customer must retain at least one designated primary contact."
        },
        "status_workflow": {
            "active": "Can create quotations, jobs, and invoices.",
            "inactive": "Filtered out from active lists; cannot be assigned new transactions."
        }
    }

    def __init__(self):
        self.provider = settings.LLM_PROVIDER
        self.azure_key = settings.AZURE_OPENAI_API_KEY
        self.azure_endpoint = settings.AZURE_OPENAI_ENDPOINT
        self.azure_deployment = settings.AZURE_OPENAI_DEPLOYMENT_NAME
        self.azure_version = settings.AZURE_OPENAI_API_VERSION
        self.gemini_key = settings.GEMINI_API_KEY
        self.openai_key = settings.OPENAI_API_KEY

    # -------------------------------------------------------------------------
    # 1. Synthetic Test Data Generation
    # -------------------------------------------------------------------------
    def generate_company_customer(self, prefix: str = "AUTOTEST_CORP") -> Dict[str, Any]:
        """Generates a complete full-field Company customer payload adhering to Singapore formats."""
        uid = uuid.uuid4().hex[:6].upper()
        phone_suffix1 = "".join([str(random.randint(0, 9)) for _ in range(6)])
        phone_suffix2 = "".join([str(random.randint(0, 9)) for _ in range(6)])
        fax_suffix = "".join([str(random.randint(0, 9)) for _ in range(6)])
        postal_suffix = "".join([str(random.randint(100, 999))])

        first = "Alexander"
        last = f"Manager_{uid}"
        disp_name = f"{prefix}_{uid}"
        comp_name = f"{prefix}_{uid} Pte Ltd"
        uen_suffix = random.choice(["M", "G", "R", "W", "K"])
        uen = f"2024{random.randint(10000, 99999)}{uen_suffix}"

        return {
            "customer_type": "Company",
            "salutation": "Mr.",
            "company_name": comp_name,
            "display_name": disp_name,
            "first_name": first,
            "last_name": last,
            "email": f"corp_{uid.lower()}@autotest-fsm.com",
            "phone": f"81{phone_suffix1}",
            "phone1": f"81{phone_suffix1}",
            "phone2": f"89{phone_suffix2}",
            "fax": f"61{fax_suffix}",
            "uen": uen,
            "website": f"https://www.{disp_name.lower().replace('_', '-')}.sg",
            "category": "Customer",
            "payment_terms": "COD",
            "old_customer_code": f"OLD-{uid}",
            "address": {
                "unit_no": f"#{random.randint(1, 15):02d}-{random.randint(1, 99):02d}",
                "street": f"{random.randint(10, 999)} Jurong East Ave {random.randint(1, 5)}",
                "postal_code": f"600{postal_suffix}",
                "country": "Singapore",
                "site_name": f"HQ Facility {uid}",
                "address_line2": f"Tower B #{uid[:2]}",
                "remark": f"Basement 1 loading bay for unit {uid}"
            }
        }

    def generate_company_update(self, current_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generates an exhaustive update payload modifying all mutable customer fields."""
        uid = uuid.uuid4().hex[:6].upper()
        p1 = f"87{''.join([str(random.randint(0, 9)) for _ in range(6)])}"
        p2 = f"83{''.join([str(random.randint(0, 9)) for _ in range(6)])}"
        fax = f"67{''.join([str(random.randint(0, 9)) for _ in range(6)])}"

        return {
            "company_name": f"{current_data['company_name']} Innovations",
            "display_name": f"{current_data['display_name']}_UPD",
            "email": f"updated_{uid.lower()}@autotest-fsm.com",
            "phone1": p1,
            "phone": p1,
            "phone2": p2,
            "fax": fax,
            "website": f"https://www.updated-{uid.lower()}.sg",
            "old_customer_code": f"UPD-{uid}"
        }

    def evaluate_field_persistence(self, expected_fields: Dict[str, Any], page_text: str) -> Dict[str, Any]:
        """
        RAG / Schema verification engine checking that all submitted field values
        are faithfully rendered on the Customer Detail page.
        """
        results = {}
        missing = []
        page_text_lower = page_text.lower()

        for key, val in expected_fields.items():
            if not val or not isinstance(val, str):
                continue
            val_clean = val.strip().lower()
            found = val_clean in page_text_lower
            results[key] = {"expected": val, "found": found}
            if not found:
                missing.append(key)

        return {
            "all_passed": len(missing) == 0,
            "checked_count": len(results),
            "missing_fields": missing,
            "field_results": results
        }

    def generate_individual_customer(self, prefix: str = "AUTOTEST_IND") -> Dict[str, Any]:
        """Generates a non-colliding Individual customer payload."""
        uid = uuid.uuid4().hex[:6].upper()
        phone_suffix = "".join([str(random.randint(0, 9)) for _ in range(7)])

        first = f"John_{uid}"
        last = f"Doe_{uid}"
        disp_name = f"{first} {last}"

        return {
            "customer_type": "Individual",
            "first_name": first,
            "last_name": last,
            "display_name": disp_name,
            "email": f"ind_{uid.lower()}@autotest-fsm.com",
            "phone": f"9{phone_suffix}",
            "category": "Residential",
            "payment_terms": "Immediate",
            "address": {
                "unit_no": f"#{random.randint(1, 25):02d}-{random.randint(1, 99):02d}",
                "street": f"Blk {random.randint(100, 999)} Tampines Street {random.randint(11, 82)}",
                "postal_code": f"520{random.randint(100, 999)}",
                "country": "Singapore"
            }
        }

    def generate_invalid_payload(self, missing_field: str = "display_name") -> Dict[str, Any]:
        """Generates a payload intentionally omitting a mandatory field to verify validation."""
        data = self.generate_company_customer(prefix="INVALID_TEST")
        if missing_field in data:
            data[missing_field] = ""
        return data

    # -------------------------------------------------------------------------
    # 2. RAG Query & Constraint Retrieval
    # -------------------------------------------------------------------------
    def retrieve_constraints(self, query: str) -> List[str]:
        """Queries the RAG business rules knowledge base."""
        query_lower = query.lower()
        results = []

        if "company" in query_lower:
            results.append(f"Company mandatory fields: {', '.join(self.BUSINESS_RULES['mandatory_fields_company'])}")
        if "individual" in query_lower or "personal" in query_lower:
            results.append(f"Individual mandatory fields: {', '.join(self.BUSINESS_RULES['mandatory_fields_individual'])}")
        if "quotation" in query_lower or "invoice" in query_lower or "dep" in query_lower:
            results.append(self.BUSINESS_RULES["relational_dependencies"]["quotations"])
            results.append(self.BUSINESS_RULES["relational_dependencies"]["invoices"])
        if "status" in query_lower or "active" in query_lower or "inactive" in query_lower:
            results.append(f"Status Active: {self.BUSINESS_RULES['status_workflow']['active']}")
            results.append(f"Status Inactive: {self.BUSINESS_RULES['status_workflow']['inactive']}")

        if not results:
            results.append("General Customer validation rules apply.")
        return results

    # -------------------------------------------------------------------------
    # 3. Semantic Toast & UI Message Evaluator (LLM with Fallback)
    # -------------------------------------------------------------------------
    def evaluate_toast_message(self, actual_toast: str, expected_intent: str) -> Dict[str, Any]:
        """
        Evaluates whether a system toast or modal alert matches the expected business intent.
        
        :param actual_toast: The raw text captured from UI toast/notification.
        :param expected_intent: 'creation_success', 'update_success', 'validation_error', 'deactivation_block', etc.
        """
        cleaned_toast = (actual_toast or "").strip().lower()

        # Keywords dictionary
        intent_patterns = {
            "creation_success": ["created", "success", "saved", "added successfully"],
            "update_success": ["updated", "success", "saved", "changes saved"],
            "delete_success": ["deleted", "removed", "success"],
            "deactivation_success": ["status updated", "inactive", "deactivated", "success"],
            "reactivation_success": ["status updated", "active", "reactivated", "success"],
            "validation_error": ["required", "valid", "already exists", "cannot be empty", "error"],
            "dependency_blocked": ["cannot delete", "cannot deactivate", "linked", "quotation", "invoice", "associated"]
        }

        # Deterministic check
        patterns = intent_patterns.get(expected_intent, [])
        matches = [p for p in patterns if p in cleaned_toast]
        deterministic_pass = len(matches) > 0

        # If LLM is configured and deterministic passes or needs semantic confirmation
        if (self.gemini_key or self.openai_key) and cleaned_toast:
            try:
                return self._llm_evaluate_toast(actual_toast, expected_intent)
            except Exception as e:
                print(f"[Customer RAG] LLM toast evaluation error: {e}. Using deterministic result.")

        return {
            "passed": deterministic_pass,
            "actual_message": actual_toast,
            "expected_intent": expected_intent,
            "matched_patterns": matches,
            "evaluator": "Deterministic Intent Matcher",
            "confidence": 100 if deterministic_pass else 0
        }

    def _llm_evaluate_toast(self, actual_toast: str, expected_intent: str) -> Dict[str, Any]:
        """Uses LLM to evaluate the toast message."""
        prompt = f"""
You are a QA verification engine.
A web UI displayed the following toast/notification:
"{actual_toast}"

The expected business intent is: "{expected_intent}".
Determine if the displayed message confirms that this intent was fulfilled.

Respond strictly in JSON format:
{{
    "passed": true_or_false,
    "confidence": 0_to_100,
    "reasoning": "brief explanation"
}}
"""
        if (self.provider in ("azure", "azure_openai")) and self.azure_key and self.azure_endpoint:
            from openai import AzureOpenAI
            client = AzureOpenAI(
                api_key=self.azure_key,
                api_version=self.azure_version,
                azure_endpoint=self.azure_endpoint
            )
            resp = client.chat.completions.create(
                model=self.azure_deployment,
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            res = json.loads(resp.choices[0].message.content)
            res["actual_message"] = actual_toast
            res["expected_intent"] = expected_intent
            res["evaluator"] = f"Azure OpenAI ({self.azure_deployment})"
            return res

        elif self.gemini_key and (self.provider == "gemini"):
            from google import genai
            client = genai.Client(api_key=self.gemini_key)
            resp = client.models.generate_content(
                model=settings.LLM_MODEL_NAME,
                contents=prompt,
                config={"response_mime_type": "application/json"}
            )
            res = json.loads(resp.text)
            res["actual_message"] = actual_toast
            res["expected_intent"] = expected_intent
            res["evaluator"] = "Gemini LLM"
            return res

        elif self.openai_key and (self.provider == "openai"):
            from openai import OpenAI
            client = OpenAI(api_key=self.openai_key)
            resp = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                response_format={"type": "json_object"}
            )
            res = json.loads(resp.choices[0].message.content)
            res["actual_message"] = actual_toast
            res["expected_intent"] = expected_intent
            res["evaluator"] = "OpenAI GPT-4o"
            return res

        raise RuntimeError("No LLM API Key configured")

    # -------------------------------------------------------------------------
    # 4. Audit Trail & Activity Log Evaluator
    # -------------------------------------------------------------------------
    def evaluate_audit_log(self, log_entries: List[str], expected_action: str) -> Dict[str, Any]:
        """
        Validates that the customer's Activity Log records the expected lifecycle action.
        """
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

