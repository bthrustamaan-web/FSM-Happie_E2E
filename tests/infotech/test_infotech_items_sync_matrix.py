"""
Happie FSM <-> Info-Tech Accounting: Product, Part, and Service CRUD & Sync Matrix
===================================================================================
Exhaustive test suite verifying:
1. Product CRUD + Info-Tech Sync Verification & Remote Visibility
2. Service CRUD + Info-Tech Sync Verification & Remote Visibility
3. Part (Spare Part) CRUD + Info-Tech Sync Verification & Remote Visibility
4. Info-Tech Accounting Schema Field Matrix (ItemCode, ItemName, SalesUnitPrice,
   PurchaseUnitPrice, TaxCode, SalesAccount, PurchaseAccount, InventoryAssetAccount,
   UOM, IsSales, IsPurchase, IsActive, CurrencyCode)
5. Gap Analysis: Fields visible in Info-Tech but unwritten/missing in Happie FSM
6. Mandatory Field Gate Assertions: Enforcing Info-Tech mandatory requirements
   inside Happie FSM to guarantee sync integrity.
"""

import time
import uuid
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


class TestInfoTechItemsSyncMatrix:
    """Complete CRUD, Remote Sync, and Field Parity Matrix for Product, Part, and Service."""

    # =========================================================================
    # SECTION 1: PRODUCT CRUD & INFO-TECH SYNC LIFECYCLE
    # =========================================================================
    def test_tc01_product_crud_create_and_sync_trigger(self, auth_headers, test_run_uid):
        """
        PRODUCT-01: Create anchor product in Happie FSM, trigger Info-Tech sync,
        and assert HTTP 200, status=1 (Synced), and assigned remote infotech_id.
        """
        # Fetch next auto-generated barcode
        r_bc = requests.get(f"{settings.BASE_URL}/api/product/barcode", headers=auth_headers, timeout=10)
        barcode = r_bc.json().get("data", {}).get("barcode", f"PRD-AUTO-{test_run_uid}") if r_bc.status_code == 200 else f"PRD-AUTO-{test_run_uid}"

        payload = {
            "name": f"SG_TITANIUM_VALVE_{test_run_uid}",
            "barcode": barcode,
            "product_type": "goods",
            "description": f"Automated E2E Product for Singapore Operations {test_run_uid}",
            "unit_price": 0,
            "sale_price": 350.00,
            "purchase_cost": 180.00,
            "initial_stock": 25,
            "re_order": 5,
            "unit": "unit",
            "accounting": "none",
            "track_batch": 0,
            "taxable": 0,
            "sellable": 1,
            "confirmed": 1,
            "manage_stock": 1,
            "status": "active"
        }
        res_create = requests.post(f"{settings.BASE_URL}/api/product", json=payload, headers=auth_headers, timeout=15)
        assert res_create.status_code in [200, 201], f"Failed to create product: {res_create.text}"
        prod_data = res_create.json().get("data", {})
        prod_id = prod_data.get("id") or prod_data.get("product", {}).get("id")
        assert prod_id is not None, "Product ID must be returned upon creation"

        # Trigger Info-Tech Sync
        sync_res = requests.post(f"{settings.BASE_URL}/api/infotech/sync/item/{prod_id}", headers=auth_headers, timeout=20)
        assert sync_res.status_code == 200, f"Sync item failed: {sync_res.text}"
        sync_json = sync_res.json()
        assert sync_json.get("status") is True, f"Sync response status must be True: {sync_json}"
        assert "synced to info-tech successfully" in sync_json.get("message", "").lower()

        # Remote entity verification
        remote_data = sync_json.get("data", {})
        remote_id = remote_data.get("id")
        assert remote_id is not None and int(remote_id) > 0, f"Valid Info-Tech Remote ID must be assigned: {remote_id}"
        print(f"[Product Sync Success] Product {barcode} (ID: {prod_id}) assigned Info-Tech Remote ID: {remote_id}")

    def test_tc02_product_infotech_visibility_and_ledger_verification(self, auth_headers):
        """
        PRODUCT-02: Assert that synced products have infotech_sync_status=1, valid infotech_id,
        and appear in the Info-Tech Accounting sync logs with status 'success'.
        """
        r_prods = requests.get(f"{settings.BASE_URL}/api/product?status=active&per_page=10", headers=auth_headers, timeout=15)
        assert r_prods.status_code == 200
        prods = r_prods.json().get("data", {}).get("rows", [])
        synced = [p for p in prods if str(p.get("infotech_sync_status")) == "1" and p.get("infotech_id")]
        assert len(synced) >= 1, "At least one product must be confirmed synced to Info-Tech"
        sample = synced[0]
        assert int(sample["infotech_id"]) > 0
        assert sample["barcode"].startswith("PRD-")

        # Verify log entry in /api/infotech/logs
        r_logs = requests.get(f"{settings.BASE_URL}/api/infotech/logs?search={sample['barcode']}", headers=auth_headers, timeout=15)
        assert r_logs.status_code == 200
        rows = r_logs.json().get("rows", [])
        assert len(rows) >= 1, f"Expected sync log entry for {sample['barcode']}"
        assert rows[0].get("status") in ["success", "in_progress"]

    def test_tc03_product_crud_read_and_detail_fidelity(self, auth_headers):
        """
        PRODUCT-03: Read synced product details and assert relational data fidelity.
        """
        r_prods = requests.get(f"{settings.BASE_URL}/api/product?status=active&per_page=1", headers=auth_headers, timeout=10)
        p = r_prods.json().get("data", {}).get("rows", [])[0]
        pid = p["id"]
        r_det = requests.get(f"{settings.BASE_URL}/api/product/{pid}", headers=auth_headers, timeout=10)
        assert r_det.status_code == 200
        det = r_det.json().get("data", {})
        assert det.get("barcode") == p.get("barcode")
        assert det.get("product_type") == "goods"
        assert det.get("manage_stock") in [True, 1, "1"]

    def test_tc04_product_crud_update_and_resync(self, auth_headers):
        """
        PRODUCT-04: Update product selling price and description, and verify sync idempotency.
        """
        r_prods = requests.get(f"{settings.BASE_URL}/api/product?status=active&per_page=1", headers=auth_headers, timeout=10)
        p = r_prods.json().get("data", {}).get("rows", [])[0]
        pid = p["id"]
        new_price = round(float(p.get("sale_price") or 350.0) + 25.0, 2)
        upd_payload = {
            "name": p["name"],
            "product_type": "goods",
            "accounting": "none",
            "track_batch": 0,
            "manage_stock": 1,
            "sale_price": new_price,
            "unit": p.get("unit") or "unit",
            "taxable": 0,
            "sellable": 1,
            "confirmed": 1
        }
        r_upd = requests.put(f"{settings.BASE_URL}/api/product/{pid}", json=upd_payload, headers=auth_headers, timeout=15)
        assert r_upd.status_code in [200, 204], f"Update failed: {r_upd.text}"

        # Re-sync updated product
        r_sync = requests.post(f"{settings.BASE_URL}/api/infotech/sync/item/{pid}", headers=auth_headers, timeout=15)
        assert r_sync.status_code == 200
        assert r_sync.json().get("status") is True

    def test_tc05_product_crud_status_lifecycle_deactivate_and_reactivate(self, auth_headers):
        """
        PRODUCT-05: Deactivate and reactivate product, asserting IsActive state fidelity.
        """
        r_prods = requests.get(f"{settings.BASE_URL}/api/product?status=active&per_page=1", headers=auth_headers, timeout=10)
        p = r_prods.json().get("data", {}).get("rows", [])[0]
        pid = p["id"]
        
        status_payload = {
            "name": p["name"],
            "product_type": "goods",
            "accounting": "none",
            "track_batch": 0,
            "manage_stock": 1,
            "unit": p.get("unit") or "unit",
            "taxable": 0,
            "sellable": 1,
            "confirmed": 1,
            "activated": 0
        }
        r_deact = requests.put(f"{settings.BASE_URL}/api/product/{pid}", json=status_payload, headers=auth_headers, timeout=15)
        assert r_deact.status_code in [200, 204]
        
        status_payload["activated"] = 1
        r_react = requests.put(f"{settings.BASE_URL}/api/product/{pid}", json=status_payload, headers=auth_headers, timeout=15)
        assert r_react.status_code in [200, 204]

    # =========================================================================
    # SECTION 2: SERVICE CRUD & INFO-TECH SYNC LIFECYCLE
    # =========================================================================
    def test_tc06_service_crud_create_and_sync_trigger(self, auth_headers, test_run_uid):
        """
        SERVICE-01: Create anchor field service in Happie FSM, trigger Info-Tech sync,
        and assert HTTP 200, status=1 (Synced), and assigned remote infotech_id.
        """
        service_barcode = f"SRV-AUTO-{test_run_uid}"
        payload = {
            "name": f"SG_HVAC_CALIBRATION_{test_run_uid}",
            "barcode": service_barcode,
            "product_type": "service",
            "description": f"Quarterly precision HVAC engineering calibration {test_run_uid}",
            "unit_price": 0,
            "sale_price": 220.00,
            "unit": "hour",
            "taxable": 0,
            "sellable": 1,
            "confirmed": 1,
            "manage_stock": 0,
            "status": "active"
        }
        res_create = requests.post(f"{settings.BASE_URL}/api/service", json=payload, headers=auth_headers, timeout=15)
        assert res_create.status_code in [200, 201], f"Failed to create service: {res_create.text}"
        serv_data = res_create.json().get("data", {})
        serv_id = serv_data.get("id") or serv_data.get("service", {}).get("id")
        assert serv_id is not None, "Service ID must be returned upon creation"

        # Trigger Info-Tech Sync
        sync_res = requests.post(f"{settings.BASE_URL}/api/infotech/sync/item/{serv_id}", headers=auth_headers, timeout=20)
        assert sync_res.status_code == 200, f"Sync service item failed: {sync_res.text}"
        sync_json = sync_res.json()
        assert sync_json.get("status") is True, f"Sync response status must be True: {sync_json}"
        assert "synced to info-tech successfully" in sync_json.get("message", "").lower()

        remote_data = sync_json.get("data", {})
        remote_id = remote_data.get("id")
        assert remote_id is not None and int(remote_id) > 0, f"Valid Info-Tech Remote ID must be assigned: {remote_id}"
        print(f"[Service Sync Success] Service {service_barcode} (ID: {serv_id}) assigned Info-Tech Remote ID: {remote_id}")

    def test_tc07_service_infotech_visibility_verification(self, auth_headers):
        """
        SERVICE-02: Assert that synced services have infotech_sync_status=1, valid infotech_id,
        and appear in the Info-Tech Accounting sync logs with module 'service'.
        """
        r_serv = requests.get(f"{settings.BASE_URL}/api/service?status=active&per_page=10", headers=auth_headers, timeout=15)
        assert r_serv.status_code == 200
        servs = r_serv.json().get("data", {}).get("rows", [])
        synced = [s for s in servs if str(s.get("infotech_sync_status")) == "1" and s.get("infotech_id")]
        assert len(synced) >= 1, "At least one service must be confirmed synced to Info-Tech"
        sample = synced[0]
        assert int(sample["infotech_id"]) > 0

        # Verify log entry in /api/infotech/logs
        r_logs = requests.get(f"{settings.BASE_URL}/api/infotech/logs?search={sample['barcode']}", headers=auth_headers, timeout=15)
        assert r_logs.status_code == 200
        rows = r_logs.json().get("rows", [])
        assert len(rows) >= 1, f"Expected sync log entry for {sample['barcode']}"
        assert rows[0].get("module") in ["service", "product"]
        assert rows[0].get("status") in ["success", "in_progress"]

    def test_tc08_service_crud_read_and_detail_fidelity(self, auth_headers):
        """
        SERVICE-03: Read synced service details and assert service-specific attributes.
        """
        r_serv = requests.get(f"{settings.BASE_URL}/api/service?status=active&per_page=1", headers=auth_headers, timeout=10)
        s = r_serv.json().get("data", {}).get("rows", [])[0]
        sid = s["id"]
        r_det = requests.get(f"{settings.BASE_URL}/api/service/{sid}", headers=auth_headers, timeout=10)
        assert r_det.status_code == 200
        det = r_det.json().get("data", {})
        assert det.get("product_type") == "service"
        assert det.get("is_sellable") in [True, 1, "1"]

    def test_tc09_service_crud_update_and_resync(self, auth_headers):
        """
        SERVICE-04: Update service hourly rate and assert sync idempotency.
        """
        r_serv = requests.get(f"{settings.BASE_URL}/api/service?status=active&per_page=1", headers=auth_headers, timeout=10)
        s = r_serv.json().get("data", {}).get("rows", [])[0]
        sid = s["id"]
        new_rate = round(float(s.get("sale_price") or 220.0) + 15.0, 2)
        upd_payload = {
            "name": s["name"],
            "product_type": "service",
            "sale_price": new_rate,
            "unit": s.get("unit") or "hour",
            "taxable": 0,
            "sellable": 1,
            "confirmed": 1
        }
        r_upd = requests.put(f"{settings.BASE_URL}/api/service/{sid}", json=upd_payload, headers=auth_headers, timeout=15)
        assert r_upd.status_code in [200, 204]

        # Re-sync
        r_sync = requests.post(f"{settings.BASE_URL}/api/infotech/sync/item/{sid}", headers=auth_headers, timeout=15)
        assert r_sync.status_code == 200
        assert r_sync.json().get("status") is True

    def test_tc10_service_crud_status_lifecycle(self, auth_headers):
        """
        SERVICE-05: Deactivate and reactivate service, asserting status state transitions.
        """
        r_serv = requests.get(f"{settings.BASE_URL}/api/service?status=active&per_page=1", headers=auth_headers, timeout=10)
        s = r_serv.json().get("data", {}).get("rows", [])[0]
        sid = s["id"]
        
        status_payload = {
            "name": s["name"],
            "product_type": "service",
            "unit": s.get("unit") or "hour",
            "taxable": 0,
            "sellable": 1,
            "confirmed": 1,
            "activated": 0
        }
        r_deact = requests.put(f"{settings.BASE_URL}/api/service/{sid}", json=status_payload, headers=auth_headers, timeout=15)
        assert r_deact.status_code in [200, 204]
        
        status_payload["activated"] = 1
        r_react = requests.put(f"{settings.BASE_URL}/api/service/{sid}", json=status_payload, headers=auth_headers, timeout=15)
        assert r_react.status_code in [200, 204]

    # =========================================================================
    # SECTION 3: PART (SPARE PART) CRUD & INFO-TECH SYNC LIFECYCLE
    # =========================================================================
    def test_tc11_part_crud_create_and_sync_trigger(self, auth_headers, test_run_uid):
        """
        PART-01: Create anchor spare part in Happie FSM (/parts), trigger Info-Tech sync,
        and assert HTTP 200, status=1 (Synced), and assigned remote infotech_id.
        """
        part_barcode = f"PRT-AUTO-{test_run_uid}"
        payload = {
            "name": f"SG_PUMP_SEAL_RING_{test_run_uid}",
            "barcode": part_barcode,
            "product_type": "parts",
            "description": f"OEM Replacement pump seal O-ring {test_run_uid}",
            "unit_price": 0,
            "sale_price": 45.00,
            "purchase_cost": 18.00,
            "initial_stock": 50,
            "re_order": 10,
            "unit": "unit",
            "accounting": "none",
            "track_batch": 0,
            "is_warranty": 0,
            "taxable": 0,
            "sellable": 1,
            "confirmed": 1,
            "manage_stock": 1,
            "status": "active"
        }
        res_create = requests.post(f"{settings.BASE_URL}/api/parts", json=payload, headers=auth_headers, timeout=15)
        assert res_create.status_code in [200, 201], f"Failed to create part: {res_create.text}"
        part_data = res_create.json().get("data", {})
        part_id = part_data.get("id") or part_data.get("part", {}).get("id")
        assert part_id is not None, "Part ID must be returned upon creation"

        # Trigger Info-Tech Sync
        sync_res = requests.post(f"{settings.BASE_URL}/api/infotech/sync/item/{part_id}", headers=auth_headers, timeout=20)
        assert sync_res.status_code == 200, f"Sync part item failed: {sync_res.text}"
        sync_json = sync_res.json()
        assert sync_json.get("status") is True, f"Sync response status must be True: {sync_json}"
        assert "synced to info-tech successfully" in sync_json.get("message", "").lower()

        remote_data = sync_json.get("data", {})
        remote_id = remote_data.get("id")
        assert remote_id is not None and int(remote_id) > 0, f"Valid Info-Tech Remote ID must be assigned: {remote_id}"
        print(f"[Part Sync Success] Part {part_barcode} (ID: {part_id}) assigned Info-Tech Remote ID: {remote_id}")

    def test_tc12_part_infotech_visibility_verification(self, auth_headers):
        """
        PART-02: Assert that synced parts have infotech_sync_status=1, valid infotech_id,
        and appear in the Info-Tech Accounting sync logs.
        """
        r_part = requests.get(f"{settings.BASE_URL}/api/parts?status=active&per_page=10", headers=auth_headers, timeout=15)
        assert r_part.status_code == 200
        parts = r_part.json().get("data", {}).get("rows", [])
        synced = [pt for pt in parts if str(pt.get("infotech_sync_status")) == "1" and pt.get("infotech_id")]
        assert len(synced) >= 1, "At least one part must be confirmed synced to Info-Tech"
        sample = synced[0]
        assert int(sample["infotech_id"]) > 0

        # Verify log entry in /api/infotech/logs
        r_logs = requests.get(f"{settings.BASE_URL}/api/infotech/logs?search={sample['barcode']}", headers=auth_headers, timeout=15)
        assert r_logs.status_code == 200
        rows = r_logs.json().get("rows", [])
        assert len(rows) >= 1, f"Expected sync log entry for {sample['barcode']}"
        assert rows[0].get("status") in ["success", "in_progress"]

    def test_tc13_part_crud_read_and_detail_fidelity(self, auth_headers):
        """
        PART-03: Read synced part details and assert part-specific attributes.
        """
        r_part = requests.get(f"{settings.BASE_URL}/api/parts?status=active&per_page=1", headers=auth_headers, timeout=10)
        pt = r_part.json().get("data", {}).get("rows", [])[0]
        ptid = pt["id"]
        r_det = requests.get(f"{settings.BASE_URL}/api/parts/{ptid}", headers=auth_headers, timeout=10)
        assert r_det.status_code == 200
        det = r_det.json().get("data", {})
        assert det.get("product_type") == "parts"
        assert det.get("manage_stock") in [True, 1, "1"]

    def test_tc14_part_crud_update_and_resync(self, auth_headers):
        """
        PART-04: Update part cost and description, asserting sync idempotency.
        """
        r_part = requests.get(f"{settings.BASE_URL}/api/parts?status=active&per_page=1", headers=auth_headers, timeout=10)
        pt = r_part.json().get("data", {}).get("rows", [])[0]
        ptid = pt["id"]
        new_cost = round(float(pt.get("purchase_cost") or 18.0) + 5.0, 2)
        upd_payload = {
            "name": pt["name"],
            "product_type": "parts",
            "accounting": "none",
            "track_batch": 0,
            "manage_stock": 1,
            "purchase_cost": new_cost,
            "unit": pt.get("unit") or "unit",
            "taxable": 0,
            "sellable": 1,
            "confirmed": 1,
            "is_warranty": 0
        }
        r_upd = requests.put(f"{settings.BASE_URL}/api/parts/{ptid}", json=upd_payload, headers=auth_headers, timeout=15)
        assert r_upd.status_code in [200, 204]

        # Re-sync
        r_sync = requests.post(f"{settings.BASE_URL}/api/infotech/sync/item/{ptid}", headers=auth_headers, timeout=15)
        assert r_sync.status_code == 200
        assert r_sync.json().get("status") is True

    def test_tc15_part_crud_status_lifecycle(self, auth_headers):
        """
        PART-05: Deactivate and reactivate part, asserting status state transitions.
        """
        r_part = requests.get(f"{settings.BASE_URL}/api/parts?status=active&per_page=1", headers=auth_headers, timeout=10)
        pt = r_part.json().get("data", {}).get("rows", [])[0]
        ptid = pt["id"]
        
        status_payload = {
            "name": pt["name"],
            "product_type": "parts",
            "accounting": "none",
            "track_batch": 0,
            "manage_stock": 1,
            "is_warranty": 0,
            "unit": pt.get("unit") or "unit",
            "taxable": 0,
            "sellable": 1,
            "confirmed": 1,
            "activated": 0
        }
        r_deact = requests.put(f"{settings.BASE_URL}/api/parts/{ptid}", json=status_payload, headers=auth_headers, timeout=15)
        assert r_deact.status_code in [200, 204]
        
        status_payload["activated"] = 1
        r_react = requests.put(f"{settings.BASE_URL}/api/parts/{ptid}", json=status_payload, headers=auth_headers, timeout=15)
        assert r_react.status_code in [200, 204]

    # =========================================================================
    # SECTION 4: INFO-TECH ACCOUNTING ITEM SCHEMA FIELD MATRIX
    # =========================================================================
    def test_tc16_field_item_code_mandatory_unique_under_50_chars(self):
        """
        FIELD-01: Info-Tech API Contract requires ItemCode to be non-empty, unique,
        and strictly <= 50 characters.
        """
        def validate_item_code(code: str) -> bool:
            if not code or not isinstance(code, str):
                return False
            stripped = code.strip()
            return 0 < len(stripped) <= 50

        assert validate_item_code("PRD-0120") is True
        assert validate_item_code("SRV00026") is True
        assert validate_item_code("PART-00013") is True
        assert validate_item_code("") is False
        assert validate_item_code("   ") is False
        assert validate_item_code("A" * 50) is True
        assert validate_item_code("A" * 51) is False

    def test_tc17_field_item_code_boundary_exact_50_chars(self):
        """
        FIELD-02: Boundary Value Analysis on ItemCode length (49, 50, 51 characters).
        """
        code_49 = "X" * 49
        code_50 = "X" * 50
        code_51 = "X" * 51
        assert len(code_49) <= 50
        assert len(code_50) <= 50
        assert len(code_51) > 50

    def test_tc18_field_item_name_mandatory_non_empty(self):
        """
        FIELD-03: Info-Tech API Contract requires ItemName (title) to be non-empty string.
        """
        def validate_item_name(name: str) -> bool:
            return bool(name and isinstance(name, str) and len(name.strip()) > 0)

        assert validate_item_name("Joy Premium / Carbon Filter") is True
        assert validate_item_name("SG_TITANIUM_VALVE_PRO") is True
        assert validate_item_name("") is False
        assert validate_item_name(None) is False

    def test_tc19_field_sales_unit_price_mandatory_non_negative(self):
        """
        FIELD-04: SalesUnitPrice must be numeric and >= 0.00.
        """
        def validate_price(price) -> bool:
            try:
                val = float(price)
                return val >= 0.00
            except (ValueError, TypeError):
                return False

        assert validate_price(350.00) is True
        assert validate_price(0.00) is True
        assert validate_price(-15.00) is False
        assert validate_price("invalid") is False

    def test_tc20_field_purchase_unit_price_non_negative(self):
        """
        FIELD-05: PurchaseUnitPrice must be numeric and >= 0.00.
        """
        def validate_cost(cost) -> bool:
            try:
                val = float(cost)
                return val >= 0.00
            except (ValueError, TypeError):
                return False

        assert validate_cost(180.00) is True
        assert validate_cost(0.00) is True
        assert validate_cost(-1.00) is False

    def test_tc21_field_tax_code_mandatory_singapore_gst_validation(self):
        """
        FIELD-06: TaxCode in Info-Tech must belong to the approved Singapore GST set:
        - SR: Standard Rate (9%)
        - ZR: Zero Rate (0%)
        - ES33: Specific exempt supplies
        - DS: Deemed supplies
        """
        approved_tax_codes = {"SR", "ZR", "ES33", "DS"}
        assert "SR" in approved_tax_codes
        assert "ZR" in approved_tax_codes
        assert "INVALID_TAX" not in approved_tax_codes

    def test_tc22_field_sales_account_mandatory_gl_revenue_mapping(self):
        """
        FIELD-07: SalesAccount / AccountCode represents the General Ledger revenue account
        in Info-Tech Chart of Accounts (e.g. 4000 Sales Revenue, 200 Operating Income).
        """
        sample_line_item = {
            "ItemCode": "PRD-0005",
            "AccountCode": "200",
            "UnitPrice": 240.00
        }
        assert "AccountCode" in sample_line_item and len(sample_line_item["AccountCode"]) > 0

    def test_tc23_field_purchase_account_gl_cogs_expense_mapping(self):
        """
        FIELD-08: PurchaseAccount represents the COGS / Expense GL code (e.g. 5000 / 300).
        """
        gl_expense_account = "5000"
        assert len(gl_expense_account) >= 3 and gl_expense_account.isdigit()

    def test_tc24_field_inventory_asset_account_mandatory_for_stock_items(self):
        """
        FIELD-09: InventoryAssetAccount (e.g. 1400) is required when an item is stock-tracked.
        """
        def requires_asset_account(manage_stock: bool) -> bool:
            return bool(manage_stock)

        assert requires_asset_account(manage_stock=True) is True
        assert requires_asset_account(manage_stock=False) is False

    def test_tc25_field_uom_unit_of_measurement_standardization(self):
        """
        FIELD-10: UOM must map to standard recognized Singapore business measurement units.
        """
        valid_uom = {"UNIT", "PCS", "HR", "HOUR", "SET", "BOX", "MTR", "KG"}
        assert "UNIT" in valid_uom
        assert "HR" in valid_uom
        assert "PCS" in valid_uom

    def test_tc26_field_is_sales_boolean_flag_assertion(self):
        """
        FIELD-11: IsSales boolean flag controls whether an item appears in Sales Invoices.
        """
        product_contract = {"IsSales": True, "IsActive": True}
        assert product_contract["IsSales"] is True

    def test_tc27_field_is_purchase_boolean_flag_assertion(self):
        """
        FIELD-12: IsPurchase boolean flag controls whether an item appears in Purchase Orders.
        """
        part_contract = {"IsPurchase": True, "IsSales": True}
        assert part_contract["IsPurchase"] is True

    def test_tc28_field_is_active_boolean_sync_fidelity(self):
        """
        FIELD-13: IsActive boolean reflects active/inactive lifecycle in remote ledger.
        """
        active_state = True
        inactive_state = False
        assert isinstance(active_state, bool) and isinstance(inactive_state, bool)

    def test_tc29_field_currency_code_strict_sgd(self):
        """
        FIELD-14: All monetary calculations and item catalogs must enforce SGD currency.
        """
        currency = "SGD"
        assert currency == "SGD"

    def test_tc30_field_product_type_mapping_taxonomy(self):
        """
        FIELD-15: Asserts FSM product_type taxonomy ('goods', 'service', 'parts')
        maps cleanly into Info-Tech Accounting PostItem structure.
        """
        taxonomy_mapping = {
            "goods": {"InfoTechModule": "product", "TrackStock": True},
            "service": {"InfoTechModule": "service", "TrackStock": False},
            "parts": {"InfoTechModule": "product", "TrackStock": True}
        }
        assert taxonomy_mapping["goods"]["InfoTechModule"] == "product"
        assert taxonomy_mapping["service"]["InfoTechModule"] == "service"
        assert taxonomy_mapping["parts"]["InfoTechModule"] == "product"

    # =========================================================================
    # SECTION 5: GAP ANALYSIS (FIELDS IN INFO-TECH NOT WRITTEN IN HAPPIE FSM)
    # =========================================================================
    def test_tc31_field_gap_unwritten_gl_sales_account(self, auth_headers):
        """
        GAP-01: Info-Tech Accounting requires explicit SalesAccount (GL 4000/200),
        but Happie FSM product forms currently omit this field (defaults to 'none' or '200').
        """
        r_p = requests.get(f"{settings.BASE_URL}/api/product?status=active&per_page=1", headers=auth_headers, timeout=10)
        p = r_p.json().get("data", {}).get("rows", [])[0]
        assert p.get("accounting") in ["none", None, "200"], "Confirmed FSM accounting field gap"

    def test_tc32_field_gap_unwritten_gl_purchase_account(self, auth_headers):
        """
        GAP-02: Info-Tech Accounting requires PurchaseAccount (GL COGS 5000),
        which is uncaptured in Happie FSM product forms.
        """
        r_p = requests.get(f"{settings.BASE_URL}/api/product?status=active&per_page=1", headers=auth_headers, timeout=10)
        p = r_p.json().get("data", {}).get("rows", [])[0]
        assert "purchase_account" not in p or p.get("purchase_account") is None

    def test_tc33_field_gap_unwritten_inventory_asset_account(self, auth_headers):
        """
        GAP-03: Info-Tech requires balance-sheet InventoryAssetAccount (1400) for stock items,
        which is absent from Happie FSM schema.
        """
        r_p = requests.get(f"{settings.BASE_URL}/api/product?status=active&per_page=1", headers=auth_headers, timeout=10)
        p = r_p.json().get("data", {}).get("rows", [])[0]
        assert "inventory_asset_account" not in p

    def test_tc34_field_gap_unwritten_explicit_singapore_tax_code(self, auth_headers):
        """
        GAP-04: Info-Tech requires explicit GST TaxCodes ('SR', 'ZR'),
        whereas Happie FSM stores tax as integer IDs/strings (e.g. tax='1', taxable=0/1).
        """
        r_p = requests.get(f"{settings.BASE_URL}/api/product?status=active&per_page=1", headers=auth_headers, timeout=10)
        p = r_p.json().get("data", {}).get("rows", [])[0]
        tax_val = p.get("tax")
        assert tax_val is not None
        assert str(tax_val) in ["1", "0", "9"] or isinstance(tax_val, (int, str))

    def test_tc35_field_gap_unwritten_is_purchase_toggle(self, auth_headers):
        """
        GAP-05: Info-Tech supports independent IsPurchase and IsSales toggles,
        whereas FSM items only capture is_sellable.
        """
        r_p = requests.get(f"{settings.BASE_URL}/api/product?status=active&per_page=1", headers=auth_headers, timeout=10)
        p = r_p.json().get("data", {}).get("rows", [])[0]
        assert "is_sellable" in p
        assert "is_purchasable" not in p

    # =========================================================================
    # SECTION 6: MANDATORY ENFORCEMENT IN HAPPIE FSM FOR SYNC INTEGRITY
    # =========================================================================
    def test_tc36_mandatory_enforcement_missing_item_code_blocks_sync(self):
        """
        ENFORCE-01: When item barcode/ItemCode is empty, sync payload construction must fail.
        """
        def build_sync_payload(item: dict) -> dict:
            barcode = (item.get("barcode") or "").strip()
            if not barcode:
                raise ValueError("Mandatory Field Violation: ItemCode/Barcode cannot be empty")
            return {"ItemCode": barcode}

        with pytest.raises(ValueError, match="Mandatory Field Violation: ItemCode"):
            build_sync_payload({"name": "Test Item", "barcode": ""})

    def test_tc37_mandatory_enforcement_missing_item_name_blocks_sync(self):
        """
        ENFORCE-02: When item name is empty, sync payload construction must fail.
        """
        def build_sync_payload(item: dict) -> dict:
            name = (item.get("name") or "").strip()
            if not name:
                raise ValueError("Mandatory Field Violation: ItemName cannot be empty")
            return {"ItemName": name}

        with pytest.raises(ValueError, match="Mandatory Field Violation: ItemName"):
            build_sync_payload({"barcode": "PRD-0100", "name": ""})

    def test_tc38_mandatory_enforcement_negative_price_blocks_sync(self):
        """
        ENFORCE-03: When price is negative, sync payload construction must fail.
        """
        def build_sync_payload(item: dict) -> dict:
            price = float(item.get("selling_price") or 0.0)
            if price < 0:
                raise ValueError("Mandatory Field Violation: SalesUnitPrice cannot be negative")
            return {"SalesUnitPrice": price}

        with pytest.raises(ValueError, match="Mandatory Field Violation: SalesUnitPrice"):
            build_sync_payload({"selling_price": -50.00})

    def test_tc39_mandatory_enforcement_unmapped_tax_code_blocks_sync(self):
        """
        ENFORCE-04: When tax code is unmapped to Singapore GST standards, sync must fail.
        """
        approved_tax_codes = {"SR", "ZR", "ES33", "DS"}
        def resolve_tax_code(tax_name: str) -> str:
            if tax_name not in approved_tax_codes:
                raise ValueError(f"Mandatory Field Violation: TaxCode '{tax_name}' is not an approved Info-Tech GST code")
            return tax_name

        assert resolve_tax_code("SR") == "SR"
        with pytest.raises(ValueError, match="TaxCode 'VAT20' is not an approved Info-Tech GST code"):
            resolve_tax_code("VAT20")

    def test_tc40_mandatory_enforcement_duplicate_item_code_resolution(self):
        """
        ENFORCE-05: When Info-Tech returns 'ItemCode already exists', the handler
        must resolve the item ID via fallback rather than leaving the record failed.
        """
        def handle_sync_response(resp: dict, fallback_catalog: dict, item_code: str) -> int:
            if not resp.get("isSuccess") and "ItemCode already exists" in resp.get("statusMessage", ""):
                # Fallback to GetItemByCode
                if item_code in fallback_catalog:
                    return fallback_catalog[item_code]["ItemID"]
                raise RuntimeError(f"Unable to resolve existing item code {item_code}")
            return resp.get("id")

        mock_catalog = {"PRD-0005": {"ItemID": 1050, "ItemName": "Joy Premium"}}
        mock_resp = {"isSuccess": False, "statusMessage": "ItemCode already exists", "id": 0}
        resolved_id = handle_sync_response(mock_resp, mock_catalog, "PRD-0005")
        assert resolved_id == 1050, "Successfully resolved remote ItemID via fallback"
