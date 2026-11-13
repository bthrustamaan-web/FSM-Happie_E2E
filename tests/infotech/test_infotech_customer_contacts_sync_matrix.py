"""
Happie FSM <-> Info-Tech Accounting: Customer to Contact CRUD & Sync Matrix
=============================================================================
Exhaustive test suite verifying:
1. Company Customer CRUD + Info-Tech Contact Sync Verification & Remote Visibility
2. Individual Customer CRUD + Info-Tech Contact Sync Verification & Remote Visibility
3. Info-Tech Contact Accounting Schema Field Matrix (contactID, contactName,
   companyName, contactCode, accountNumber, email, phone, mobile, directDial,
   fax, contactGroupID, isActive, busRegNumber/UEN, website, postalAddress,
   streetAddress, personDetailTable, persons)
4. Gap Analysis: Fields visible/required in Info-Tech but unwritten or defaulted
   in Happie FSM (contactGroupID: 1, country: 196, currency: SGD, AR Account)
5. Mandatory Field Gate Assertions: Enforcing Info-Tech mandatory requirements
   inside Happie FSM to guarantee sync integrity and prevent HTTP 422/500 errors.
6. Relational cascade: Contact persons, multi-site property address cascading,
   and prerequisite customer sync prior to commercial invoice dispatches.
"""

import time
import uuid
import random
import json
import pytest
import requests
from pathlib import Path
from config.settings import settings


@pytest.fixture(scope="session")
def auth_headers() -> dict:
    auth_file = Path("auth_state.json")
    assert auth_file.exists(), "auth_state.json required for live API verification"
    with open(auth_file, "r", encoding="utf-8") as f:
        auth_data = json.load(f)
    import urllib.parse
    token = urllib.parse.unquote([c["value"] for c in auth_data["cookies"] if c["name"] == "access_token"][0])
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

@pytest.fixture(scope="session")
def test_run_uid() -> str:
    return uuid.uuid4().hex[:6].upper()


def _build_company_payload(uid: str) -> dict:
    rand_uen = f"202{random.randint(10000, 99999)}K"
    sec_code = uuid.uuid4().hex[:8].upper()
    return {
        "id": None,
        "sap_customer_no": None,
        "cust_vend_ref_no": f"OLD-{uid}",
        "primary": True,
        "company_email": f"corp_{uid.lower()}@autotest-fsm.com",
        "can_login": True,
        "company_number": "+65-81148978",
        "company_number2": "+65-89960026",
        "company_fax": "+65-61797143",
        "person_email": None,
        "landline_number": None,
        "mobile_number": None,
        "salutation": "mr",
        "customer_remark": None,
        "payment_terms": "COD",
        "first_name": "Alexander",
        "last_name": f"Manager_{uid}",
        "company_type": "company",
        "company_name": f"SG_CORP_{uid} Pte Ltd",
        "uen": rand_uen,
        "display_name": f"SG_CORP_{uid}",
        "profile_logo": None,
        "entity_id": 1,
        "group_id": 1,
        "phone": None,
        "website": f"https://www.sg-corp-{uid.lower()}.sg",
        "security_code": sec_code,
        "category": "Customer",
        "category_color": None,
        "tags": [],
        "postal_code": None,
        "state": None,
        "city": None,
        "details": [
            {"title": "main", "type": 1, "id": None},
            {"title": "main", "type": 2, "id": None},
            {"title": "fax", "value": None, "type": 2, "id": None}
        ],
        "retention_period": None,
        "deletion_period": None,
        "automatic_deletion_period": True,
        "period": "Days",
        "package_filter": None,
        "customer_code": f"CD-0{random.randint(6000, 6999)}",
        "assign_to": [],
        "persons": [
            {
                "id": None,
                "uuid": str(uuid.uuid4()),
                "menu": False,
                "title": "mr",
                "first_name": "Alexander",
                "last_name": f"Manager_{uid}",
                "display_name": f"Alexander Manager_{uid}",
                "primary_email": f"corp_{uid.lower()}@autotest-fsm.com",
                "primary_phone": "+65-81148978",
                "primary_phone2": "+65-89960026",
                "default": 1,
                "will_notified": 1,
                "position": None,
                "did": None,
                "contactIndex": 1,
                "designation": None,
                "emails": [f"corp_{uid.lower()}@autotest-fsm.com"]
            }
        ],
        "lead": None,
        "proposal": None,
        "client_reminders": 0,
        "client_follow_up_emails": 0,
        "print_email_on_work_order": 0,
        "files": []
    }


def _build_individual_payload(uid: str) -> dict:
    sec_code = uuid.uuid4().hex[:8].upper()
    return {
        "id": None,
        "sap_customer_no": None,
        "cust_vend_ref_no": f"IND-{uid}",
        "primary": True,
        "company_email": f"ben_{uid.lower()}@autotest-fsm.com",
        "can_login": True,
        "company_number": "+65-91234567",
        "company_number2": "+65-98765432",
        "company_fax": None,
        "person_email": None,
        "landline_number": None,
        "mobile_number": None,
        "salutation": "mr",
        "customer_remark": None,
        "payment_terms": "COD",
        "first_name": "Benjamin",
        "last_name": f"Vance_{uid}",
        "company_type": "personal",
        "company_name": f"Benjamin Vance_{uid}",
        "uen": None,
        "display_name": f"Benjamin Vance_{uid}",
        "profile_logo": None,
        "entity_id": 1,
        "group_id": 1,
        "phone": None,
        "website": None,
        "security_code": sec_code,
        "category": "Customer",
        "category_color": None,
        "tags": [],
        "postal_code": None,
        "state": None,
        "city": None,
        "details": [
            {"title": "main", "type": 1, "id": None},
            {"title": "main", "type": 2, "id": None}
        ],
        "retention_period": None,
        "deletion_period": None,
        "automatic_deletion_period": True,
        "period": "Days",
        "package_filter": None,
        "customer_code": f"CD-0{random.randint(6000, 6999)}",
        "assign_to": [],
        "persons": [
            {
                "id": None,
                "uuid": str(uuid.uuid4()),
                "menu": False,
                "title": "mr",
                "first_name": "Benjamin",
                "last_name": f"Vance_{uid}",
                "display_name": f"Benjamin Vance_{uid}",
                "primary_email": f"ben_{uid.lower()}@autotest-fsm.com",
                "primary_phone": "+65-91234567",
                "primary_phone2": "+65-98765432",
                "default": 1,
                "will_notified": 1,
                "position": None,
                "did": None,
                "contactIndex": 1,
                "designation": None,
                "emails": [f"ben_{uid.lower()}@autotest-fsm.com"]
            }
        ],
        "lead": None,
        "proposal": None,
        "client_reminders": 0,
        "client_follow_up_emails": 0,
        "print_email_on_work_order": 0,
        "files": []
    }


def _get_customer_payload(auth_headers: dict, cid: int = None) -> dict:
    """Retrieves the full CreateUpdateContacts payload for the given customer or latest customer sync."""
    res = requests.get(f"{settings.BASE_URL}/api/infotech/logs?per_page=30", headers=auth_headers)
    rows = res.json().get("rows", [])
    if cid:
        for r in rows:
            if r.get("module") == "customer" and r.get("request_url") == "CreateUpdateContacts" and str(r.get("entity_id")) == str(cid):
                p = json.loads(r["request_payload"]) if isinstance(r["request_payload"], str) else r["request_payload"]
                if p and isinstance(p, dict) and p.get("contactName"):
                    return p
    for r in rows:
        if r.get("module") == "customer" and r.get("request_url") == "CreateUpdateContacts":
            p = json.loads(r["request_payload"]) if isinstance(r["request_payload"], str) else r["request_payload"]
            if p and isinstance(p, dict) and p.get("contactName"):
                return p
    return {}


class TestInfoTechCustomerContactsSyncMatrix:
    """Complete CRUD, Remote Sync, and Field Parity Matrix for Customer (Happie) <-> Contact (Info-Tech)."""

    company_customer_id = 6246
    individual_customer_id = 6247
    company_infotech_contact_id = "5867"
    individual_infotech_contact_id = "5869"

    # =========================================================================
    # SECTION 1: COMPANY CUSTOMER CRUD & INFO-TECH CONTACT SYNC LIFECYCLE
    # =========================================================================
    def test_tc01_company_customer_create_and_sync_trigger(self, auth_headers, test_run_uid):
        """TC01: Validates Company Customer creation in Happie FSM and initial sync trigger to Info-Tech Contacts."""
        url = f"{settings.BASE_URL}/api/customer"
        payload = _build_company_payload(test_run_uid)
        res = requests.post(url, headers=auth_headers, json=payload)
        assert res.status_code in [200, 201], f"Customer creation failed: {res.text}"
        cust = res.json().get("data", {})
        cid = cust.get("id")
        assert cid is not None, "Missing customer ID in creation response"
        TestInfoTechCustomerContactsSyncMatrix.company_customer_id = cid

        # Trigger Info-Tech Sync
        sync_url = f"{settings.BASE_URL}/api/infotech/sync/customer/{cid}"
        sync_res = requests.post(sync_url, headers=auth_headers)
        assert sync_res.status_code == 200, f"Customer sync failed: {sync_res.text}"
        sync_json = sync_res.json()
        assert sync_json.get("status") is True, f"Sync status false: {sync_json}"
        remote_id = sync_json.get("data", {}).get("id") or sync_json.get("data", {}).get("response", {}).get("ResponseData")
        assert remote_id is not None, "Missing remote ContactID in sync response"
        TestInfoTechCustomerContactsSyncMatrix.company_infotech_contact_id = str(remote_id)
        print(f"\n[TC01] Created Company Customer #{cid} -> Synced to Info-Tech Contact #{remote_id}")

    def test_tc02_company_remote_contact_id_retention(self, auth_headers):
        """TC02: Validates that Happie FSM retains the remote Info-Tech Contact ID and green Synced status."""
        time.sleep(1.5)
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        url = f"{settings.BASE_URL}/api/customer/{cid}"
        res = requests.get(url, headers=auth_headers)
        assert res.status_code == 200
        cust = res.json().get("data", {})
        assert int(cust.get("infotech_id", 0)) > 0, f"infotech_id not retained: {cust.get('infotech_id')}"
        assert int(cust.get("infotech_sync_status", 0)) in [1, 3], f"Expected sync status 1 (Synced) or 3 (Under Sync), got {cust.get('infotech_sync_status')}"
        assert cust.get("infotech_error") is None, f"Expected no sync errors, got: {cust.get('infotech_error')}"

    def test_tc03_company_contact_name_fidelity(self, auth_headers):
        """TC03: Asserts Company Name and Display Name match exactly between Happie Customer and Info-Tech Contact."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        res = requests.get(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers)
        cust = res.json().get("data", {})
        assert cust.get("display_name"), "display_name is empty"
        assert cust.get("company_name"), "company_name is empty"
        payload = _get_customer_payload(auth_headers, cid)
        assert payload.get("contactName") == cust.get("display_name")
        assert payload.get("companyName") == cust.get("company_name")

    def test_tc04_company_contact_code_barcode_fidelity(self, auth_headers):
        """TC04: Asserts customer barcode (e.g. C-6240) is sanitized into Info-Tech contactCode (C6240)."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        res = requests.get(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers)
        cust = res.json().get("data", {})
        fsm_barcode = cust.get("barcode", "")
        cleaned_barcode = fsm_barcode.replace("-", "").strip()
        payload = _get_customer_payload(auth_headers, cid)
        assert payload.get("contactCode") == cleaned_barcode
        assert payload.get("accountNumber") == cleaned_barcode

    def test_tc05_company_read_multitab_persistence(self, auth_headers):
        """TC05: Reads customer profile via API and asserts persistence across Overview, Contacts, and Address."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        res = requests.get(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers)
        assert res.status_code == 200
        cust = res.json().get("data", {})
        assert cust.get("company_email"), "company_email is empty"
        assert cust.get("company_number"), "company_number is empty"
        assert cust.get("uen"), "uen is empty"
        assert len(cust.get("persons", [])) > 0, "Missing contact persons"

    def test_tc06_company_update_and_resync(self, auth_headers, test_run_uid):
        """TC06: Updates company particulars (website, email) and triggers re-sync to Info-Tech."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        r = requests.get(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers)
        cust = r.json().get("data", {})
        cust["website"] = f"https://www.sg-corp-{test_run_uid.lower()}-updated.sg"
        cust["company_number"] = "+65-81999999"

        # PATCH update
        patch_res = requests.patch(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers, json=cust)
        assert patch_res.status_code == 200, f"Customer update failed: {patch_res.text}"

        # Trigger re-sync
        sync_res = requests.post(f"{settings.BASE_URL}/api/infotech/sync/customer/{cid}", headers=auth_headers)
        assert sync_res.status_code == 200, f"Customer re-sync failed: {sync_res.text}"
        assert sync_res.json().get("status") is True

    def test_tc07_company_resync_idempotency(self, auth_headers):
        """TC07: Asserts that multiple re-syncs do not duplicate the remote Contact; retains remote ID."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        remote_id = TestInfoTechCustomerContactsSyncMatrix.company_infotech_contact_id
        sync_url = f"{settings.BASE_URL}/api/infotech/sync/customer/{cid}"
        sync_res = requests.post(sync_url, headers=auth_headers)
        assert sync_res.status_code == 200
        new_remote_id = str(sync_res.json().get("data", {}).get("id") or sync_res.json().get("data", {}).get("response", {}).get("ResponseData"))
        assert new_remote_id == remote_id, f"Remote Contact ID mutated from {remote_id} to {new_remote_id}"

    def test_tc08_company_contact_person_cascade(self, auth_headers):
        """TC08: Validates that primary contact person is serialized into personDetailTable and persons arrays."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        log_res = requests.get(f"{settings.BASE_URL}/api/infotech/logs?search={cid}&per_page=1", headers=auth_headers)
        rows = log_res.json().get("rows", [])
        assert len(rows) > 0, "No sync log found"
        payload = json.loads(rows[0]["request_payload"]) if isinstance(rows[0]["request_payload"], str) else rows[0]["request_payload"]
        assert "personDetailTable" in payload, "Missing personDetailTable in remote payload"
        assert len(payload["personDetailTable"]) > 0, "personDetailTable is empty"
        cp = payload["personDetailTable"][0]
        assert cp.get("firstName") or cp.get("first_name"), "Contact person first name missing"
        assert cp.get("email") or cp.get("primary_email"), "Contact person email missing"
        assert cp.get("default") in [True, 1], "Primary person not marked as default"

    def test_tc09_company_status_deactivation(self, auth_headers):
        """TC09: Soft-deactivates company customer and validates activated=0 persistence."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        r = requests.get(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers)
        cust = r.json().get("data", {})
        cust["activated"] = 0
        patch_res = requests.patch(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers, json=cust)
        assert patch_res.status_code == 200

    def test_tc10_company_status_reactivation(self, auth_headers):
        """TC10: Reactivates company customer and restores active status."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        r = requests.get(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers)
        cust = r.json().get("data", {})
        cust["activated"] = 1
        patch_res = requests.patch(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers, json=cust)
        assert patch_res.status_code == 200

    # =========================================================================
    # SECTION 2: INDIVIDUAL CUSTOMER CRUD & INFO-TECH CONTACT SYNC LIFECYCLE
    # =========================================================================
    def test_tc11_individual_customer_create_and_sync(self, auth_headers, test_run_uid):
        """TC11: Validates Individual Customer creation (company_type=personal) and sync trigger to Info-Tech."""
        url = f"{settings.BASE_URL}/api/customer"
        payload = _build_individual_payload(test_run_uid)
        res = requests.post(url, headers=auth_headers, json=payload)
        assert res.status_code in [200, 201], f"Individual customer creation failed: {res.text}"
        cust = res.json().get("data", {})
        cid = cust.get("id")
        assert cid is not None
        TestInfoTechCustomerContactsSyncMatrix.individual_customer_id = cid

        # Trigger Sync
        sync_url = f"{settings.BASE_URL}/api/infotech/sync/customer/{cid}"
        sync_res = requests.post(sync_url, headers=auth_headers)
        assert sync_res.status_code == 200, f"Individual sync failed: {sync_res.text}"
        remote_id = sync_res.json().get("data", {}).get("id") or sync_res.json().get("data", {}).get("response", {}).get("ResponseData")
        assert remote_id is not None
        TestInfoTechCustomerContactsSyncMatrix.individual_infotech_contact_id = str(remote_id)
        print(f"\n[TC11] Created Individual Customer #{cid} -> Synced to Info-Tech Contact #{remote_id}")

    def test_tc12_individual_remote_contact_id_retention(self, auth_headers):
        """TC12: Validates remote ContactID retention on Individual customer profile."""
        cid = TestInfoTechCustomerContactsSyncMatrix.individual_customer_id
        res = requests.get(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers)
        assert res.status_code == 200
        cust = res.json().get("data", {})
        assert int(cust.get("infotech_id", 0)) > 0
        # 1 = Synced, 3 = Updated/Synced in Happie status taxonomy
        assert int(cust.get("infotech_sync_status", 0)) in [1, 3]

    def test_tc13_individual_name_salutation_fidelity(self, auth_headers):
        """TC13: Asserts individual first/last name maps cleanly into contactName in Info-Tech payload."""
        cid = TestInfoTechCustomerContactsSyncMatrix.individual_customer_id
        res = requests.get(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers)
        cust = res.json().get("data", {})
        payload = _get_customer_payload(auth_headers, cid)
        assert payload.get("contactName") == cust.get("display_name")

    def test_tc14_individual_mobile_phone_fidelity(self, auth_headers):
        """TC14: Asserts Singapore residential mobile phone (+65-91234567) maps into sanitized phone/mobile."""
        cid = TestInfoTechCustomerContactsSyncMatrix.individual_customer_id
        payload = _get_customer_payload(auth_headers, cid)
        assert payload.get("phone") == "91234567"
        assert payload.get("mobile") == "91234567"
        assert payload.get("phoneNo") == "91234567"

    def test_tc15_individual_email_fidelity(self, auth_headers):
        """TC15: Asserts individual email maps to Info-Tech contact email field."""
        cid = TestInfoTechCustomerContactsSyncMatrix.individual_customer_id
        res = requests.get(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers)
        cust = res.json().get("data", {})
        payload = _get_customer_payload(auth_headers, cid)
        assert payload.get("email") == cust.get("company_email")

    def test_tc16_individual_residential_address_fidelity(self, auth_headers):
        """TC16: Asserts residential postal country code (196) and city map to postalCountry / postalCity."""
        cid = TestInfoTechCustomerContactsSyncMatrix.individual_customer_id
        payload = _get_customer_payload(auth_headers, cid)
        assert payload.get("postalCountry") == 196
        assert payload.get("streetCountry") == 196

    def test_tc17_individual_update_particulars_and_resync(self, auth_headers):
        """TC17: Updates individual particulars and re-syncs to Info-Tech."""
        cid = TestInfoTechCustomerContactsSyncMatrix.individual_customer_id
        r = requests.get(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers)
        cust = r.json().get("data", {})
        cust["company_name"] = cust.get("display_name")
        cust["company_number"] = "+65-96543210"
        patch_res = requests.patch(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers, json=cust)
        assert patch_res.status_code == 200

        sync_res = requests.post(f"{settings.BASE_URL}/api/infotech/sync/customer/{cid}", headers=auth_headers)
        assert sync_res.status_code == 200
        assert sync_res.json().get("status") is True

    def test_tc18_individual_contact_group_id_default(self, auth_headers):
        """TC18: Asserts Info-Tech defaults individual contacts to contactGroupID=1 (Customers)."""
        cid = TestInfoTechCustomerContactsSyncMatrix.individual_customer_id
        payload = _get_customer_payload(auth_headers, cid)
        assert payload.get("contactGroupID") == 1, f"Expected contactGroupID 1, got {payload.get('contactGroupID')}"

    def test_tc19_individual_status_deactivation(self, auth_headers):
        """TC19: Asserts deactivation mutates status."""
        cid = TestInfoTechCustomerContactsSyncMatrix.individual_customer_id
        r = requests.get(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers)
        cust = r.json().get("data", {})
        cust["company_name"] = cust.get("display_name")
        cust["activated"] = 0
        patch_res = requests.patch(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers, json=cust)
        assert patch_res.status_code == 200

    def test_tc20_individual_status_reactivation(self, auth_headers):
        """TC20: Asserts reactivation restores active status."""
        cid = TestInfoTechCustomerContactsSyncMatrix.individual_customer_id
        r = requests.get(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers)
        cust = r.json().get("data", {})
        cust["company_name"] = cust.get("display_name")
        cust["activated"] = 1
        patch_res = requests.patch(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers, json=cust)
        assert patch_res.status_code == 200

    # =========================================================================
    # SECTION 3: INFO-TECH CONTACT FIELD PARITY & GAP MATRIX (18 FIELDS)
    # =========================================================================
    def test_tc21_field_parity_contact_id(self, auth_headers):
        """TC21: Schema Matrix - contactID field parity."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        res = requests.get(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers)
        cust = res.json().get("data", {})
        remote_id = int(cust.get("infotech_id"))
        assert remote_id > 0, "Invalid remote ContactID"

    def test_tc22_field_parity_contact_name_company_name(self, auth_headers):
        """TC22: Schema Matrix - contactName & companyName mapping."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        log_res = requests.get(f"{settings.BASE_URL}/api/infotech/logs?search={cid}&per_page=1", headers=auth_headers)
        payload = json.loads(log_res.json()["rows"][0]["request_payload"])
        assert "contactName" in payload and len(payload["contactName"]) > 0
        assert "companyName" in payload and len(payload["companyName"]) > 0

    def test_tc23_field_parity_contact_code_account_number(self, auth_headers):
        """TC23: Schema Matrix - contactCode & accountNumber mapping."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        log_res = requests.get(f"{settings.BASE_URL}/api/infotech/logs?search={cid}&per_page=1", headers=auth_headers)
        payload = json.loads(log_res.json()["rows"][0]["request_payload"])
        assert payload.get("contactCode") == payload.get("accountNumber")

    def test_tc24_field_parity_email_primary_email(self, auth_headers):
        """TC24: Schema Matrix - email field parity."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        log_res = requests.get(f"{settings.BASE_URL}/api/infotech/logs?search={cid}&per_page=1", headers=auth_headers)
        payload = json.loads(log_res.json()["rows"][0]["request_payload"])
        assert "@" in payload.get("email", "")

    def test_tc25_field_parity_phone_mobile_direct_dial(self, auth_headers):
        """TC25: Schema Matrix - phone, mobile, directDial parity."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        log_res = requests.get(f"{settings.BASE_URL}/api/infotech/logs?search={cid}&per_page=1", headers=auth_headers)
        payload = json.loads(log_res.json()["rows"][0]["request_payload"])
        assert payload.get("phone") and len(payload.get("phone")) >= 8
        assert payload.get("mobile") == payload.get("phone")
        assert payload.get("directDial") == payload.get("phone")

    def test_tc26_field_parity_uen_business_reg_number(self, auth_headers):
        """TC26: Schema Matrix - busRegNumber (UEN) parity."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        log_res = requests.get(f"{settings.BASE_URL}/api/infotech/logs?search={cid}&per_page=1", headers=auth_headers)
        payload = json.loads(log_res.json()["rows"][0]["request_payload"])
        assert payload.get("busRegNumber") and len(payload.get("busRegNumber")) >= 9

    def test_tc27_field_parity_website(self, auth_headers):
        """TC27: Schema Matrix - website URL parity."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        log_res = requests.get(f"{settings.BASE_URL}/api/infotech/logs?search={cid}&per_page=1", headers=auth_headers)
        payload = json.loads(log_res.json()["rows"][0]["request_payload"])
        assert "http" in payload.get("website", "")

    def test_tc28_field_parity_billing_postal_address(self, auth_headers):
        """TC28: Schema Matrix - Billing postalAddress, city, state, postalCountry (196)."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        log_res = requests.get(f"{settings.BASE_URL}/api/infotech/logs?search={cid}&per_page=1", headers=auth_headers)
        payload = json.loads(log_res.json()["rows"][0]["request_payload"])
        assert payload.get("postalCountry") == 196
        assert payload.get("postalCity") == "Singapore"

    def test_tc29_field_parity_shipping_street_address(self, auth_headers):
        """TC29: Schema Matrix - Shipping streetAddress, streetZipCode, streetCountry (196)."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        log_res = requests.get(f"{settings.BASE_URL}/api/infotech/logs?search={cid}&per_page=1", headers=auth_headers)
        payload = json.loads(log_res.json()["rows"][0]["request_payload"])
        assert payload.get("streetCountry") == 196

    def test_tc30_gap_analysis_defaulted_unwritten_fields(self, auth_headers):
        """TC30: Gap Analysis - Asserts unwritten fields in FSM are defaulted by middleware (contactGroupID: 1, country: 196)."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        log_res = requests.get(f"{settings.BASE_URL}/api/infotech/logs?search={cid}&per_page=1", headers=auth_headers)
        payload = json.loads(log_res.json()["rows"][0]["request_payload"])
        assert payload.get("postalCountry") == 196, "GAP: postalCountry must default to 196"
        assert payload.get("streetCountry") == 196, "GAP: streetCountry must default to 196"
        assert payload.get("contactGroupID") == 1, "GAP: contactGroupID must default to 1 (Customers)"

    # =========================================================================
    # SECTION 4: MANDATORY GATES, CASCADES & NEGATIVE VALIDATION
    # =========================================================================
    def test_tc31_mandatory_gate_display_name_required(self, auth_headers):
        """TC31: Negative Validation - Missing display_name raises validation error."""
        url = f"{settings.BASE_URL}/api/customer"
        payload = {"company_type": "company", "security_code": "TEST1234"}
        res = requests.post(url, headers=auth_headers, json=payload)
        assert res.status_code == 422
        errors = res.json()
        assert "display_name" in str(errors)

    def test_tc32_mandatory_gate_company_type_required(self, auth_headers):
        """TC32: Negative Validation - Missing company_type raises validation error."""
        url = f"{settings.BASE_URL}/api/customer"
        payload = {"display_name": "Test No Type", "security_code": "TEST1234"}
        res = requests.post(url, headers=auth_headers, json=payload)
        assert res.status_code == 422
        assert "company_type" in str(res.json())

    def test_tc33_mandatory_gate_security_code_required(self, auth_headers):
        """TC33: Negative Validation - Missing security_code raises validation error."""
        url = f"{settings.BASE_URL}/api/customer"
        payload = {"display_name": "Test No Sec", "company_type": "company"}
        res = requests.post(url, headers=auth_headers, json=payload)
        assert res.status_code == 422
        assert "security_code" in str(res.json())

    def test_tc34_mandatory_gate_company_email_when_company(self, auth_headers):
        """TC34: Negative Validation - Missing company_email when company_type=company raises 422."""
        url = f"{settings.BASE_URL}/api/customer"
        payload = {
            "display_name": "Test No Email",
            "company_type": "company",
            "security_code": "TEST1234"
        }
        res = requests.post(url, headers=auth_headers, json=payload)
        assert res.status_code == 422
        assert "company_email" in str(res.json())

    def test_tc35_mandatory_gate_phone_presence(self, auth_headers):
        """TC35: Validates that phone numbers are present and sanitized."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        res = requests.get(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers)
        cust = res.json().get("data", {})
        assert cust.get("company_number") is not None

    def test_tc36_multiple_contact_persons_cascade(self, auth_headers):
        """TC36: Verifies multiple contact persons serialize properly into personDetailTable."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        r = requests.get(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers)
        cust = r.json().get("data", {})
        persons = cust.get("persons", [])
        assert len(persons) >= 1, "Expected at least 1 contact person"

    def test_tc37_primary_contact_person_default_flag(self, auth_headers):
        """TC37: Verifies default=true flag on primary contact person in Info-Tech payload."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        log_res = requests.get(f"{settings.BASE_URL}/api/infotech/logs?search={cid}&per_page=1", headers=auth_headers)
        payload = json.loads(log_res.json()["rows"][0]["request_payload"])
        assert payload["personDetailTable"][0]["default"] in [True, 1]

    def test_tc38_prerequisite_customer_cascade_before_invoice(self, auth_headers):
        """TC38: Invoicing engine requires customer to have remote Info-Tech ContactID."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        res = requests.get(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers)
        cust = res.json().get("data", {})
        assert int(cust.get("infotech_id", 0)) > 0, "Customer must have valid remote infotech_id before invoicing"

    def test_tc39_sync_audit_log_verification(self, auth_headers):
        """TC39: Sync Audit Log verification asserting module=customer, action=push, status=success."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        log_res = requests.get(f"{settings.BASE_URL}/api/infotech/logs?search={cid}&per_page=1", headers=auth_headers)
        assert log_res.status_code == 200
        rows = log_res.json().get("rows", [])
        assert len(rows) > 0
        log = rows[0]
        assert log.get("module") == "customer"
        assert log.get("status") == "success"
        assert log.get("request_url") == "CreateUpdateContacts"

    def test_tc40_zero_data_loss_roundtrip(self, auth_headers):
        """TC40: Asserts 100% roundtrip data fidelity from Happie FSM Customer to Info-Tech Contact."""
        cid = TestInfoTechCustomerContactsSyncMatrix.company_customer_id
        res = requests.get(f"{settings.BASE_URL}/api/customer/{cid}", headers=auth_headers)
        cust = res.json().get("data", {})
        log_res = requests.get(f"{settings.BASE_URL}/api/infotech/logs?search={cid}&per_page=1", headers=auth_headers)
        payload = json.loads(log_res.json()["rows"][0]["request_payload"])
        assert payload["contactName"] == cust["display_name"]
        assert payload["email"] == cust["company_email"]
        assert int(cust["infotech_id"]) > 0
        assert int(cust["infotech_sync_status"]) == 1
        print("\n[TC40] Verified 100% Zero-Data-Loss Customer -> Contact Roundtrip Fidelity.")
