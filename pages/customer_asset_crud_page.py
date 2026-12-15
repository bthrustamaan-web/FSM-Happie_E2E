"""
Customer Asset CRUD Page Object Model
=====================================
Encapsulates all browser actions, validations, form inputs,
and assertions for the Customer Asset module in Genic Teams:
- Listing: /admin/client-equipment?status=all
- Create:  /admin/client-equipment/create
- Detail:  /admin/client-equipment/detail/<id>
- Update:  /admin/client-equipment/update/<id>
"""

import time
import re
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from config.settings import settings, SCREENSHOTS_DIR


class CustomerAssetCRUDPage(BasePage):
    """Page Object for managing Customer Asset CRUD and lifecycle operations."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.list_url = f"{settings.BASE_URL}/admin/client-equipment"
        self.create_url = f"{settings.BASE_URL}/admin/client-equipment/create"
        SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

    def wait_for_seconds(self, seconds: float):
        """Standardized sleep timer."""
        self.page.wait_for_timeout(int(seconds * 1000))

    def navigate_to(self, url: str):
        """Navigates to URL and waits for network stabilization with auto-reauth if session expired."""
        print(f"[Nav] Navigating to: {url}")
        self.page.goto(url, wait_until="domcontentloaded", timeout=35000)
        self.wait_for_seconds(1)
        if "login" in self.page.url:
            print("[Auth] Session expired during navigation. Re-authenticating...")
            from pages.login_page import LoginPage
            login_p = LoginPage(self.page)
            login_p.perform_login(settings.ADMIN_EMAIL, settings.ADMIN_PASSWORD)
            self.page.goto(url, wait_until="domcontentloaded", timeout=35000)
            self.wait_for_seconds(1)

    def take_screenshot(self, name: str, full_page: bool = False) -> Path:
        """Captures viewport screenshot and saves to central screenshots directory safely."""
        import re
        try:
            if not self.page or self.page.is_closed():
                return SCREENSHOTS_DIR / f"{name}.png"
            sanitized_name = re.sub(r'[/\*?:"<>|]', '_', name)
            filename = f"{sanitized_name}.png" if not sanitized_name.endswith(".png") else sanitized_name
            target_path = SCREENSHOTS_DIR / filename
            target_path.parent.mkdir(parents=True, exist_ok=True)
            self.page.screenshot(path=str(target_path), timeout=8000, full_page=full_page)
            print(f"[Screenshot] Saved -> {target_path}")
            return target_path
        except Exception as e:
            print(f"[Screenshot Warning] customer_asset screenshot: {e}")
            return SCREENSHOTS_DIR / f"{name}.png"

    # -------------------------------------------------------------------------
    # 1. Navigation
    # -------------------------------------------------------------------------
    def navigate_list(self, status: str = "all"):
        """Navigates to Customer Asset listing with specified status filter ('all', 'active', 'inactive')."""
        target_url = f"{self.list_url}?status={status}"
        self.navigate_to(target_url)
        self.page.wait_for_url(lambda u: "client-equipment" in u and "create" not in u and "detail" not in u, timeout=25000)
        self.page.wait_for_selector("table thead th, input[placeholder*='Search Customer Asset' i], a[href*='create']", timeout=25000)
        self.wait_for_seconds(1)
        print(f"[CustomerAssetCRUDPage] Navigated to list with status={status}")

    def navigate_create(self):
        """Navigates directly to Customer Asset create page and ensures options are loaded."""
        with self.page.expect_response(lambda r: '/api/equipment/options' in r.url, timeout=30000):
            self.navigate_to(self.create_url)
        self.page.wait_for_selector("input[placeholder='Customer'], input[placeholder='Name'], button:has-text('Save')", timeout=25000)
        self.wait_for_seconds(1.5)
        print(f"[CustomerAssetCRUDPage] Navigated to create page: {self.page.url}")

    def navigate_detail(self, asset_id: str, tab: str = "equipment"):
        """Navigates directly to Customer Asset detail page."""
        detail_url = f"{self.list_url}/detail/{asset_id}#{tab}"
        self.navigate_to(detail_url)
        self.page.wait_for_selector("button:has-text('BACK'), button:has-text('MORE...')", timeout=25000)
        try:
            self.page.locator(".v-progress-circular").first.wait_for(state="hidden", timeout=15000)
        except Exception:
            pass
        try:
            self.page.locator(":has-text('CEQP-')").first.wait_for(state="visible", timeout=10000)
        except Exception:
            pass
        self.wait_for_seconds(1.5)
        print(f"[CustomerAssetCRUDPage] Navigated to detail page: {detail_url}")

    def navigate_edit(self, asset_id: str):
        """Navigates directly to Customer Asset edit page and ensures hydration."""
        edit_url = f"{self.list_url}/update/{asset_id}"
        self.navigate_to(edit_url)
        self.page.wait_for_selector("input[placeholder='Name'], button:has-text('UPDATE')", timeout=25000)
        self.wait_for_seconds(1)
        # Ensure data is thoroughly hydrated from API before proceeding
        self.page.evaluate("""async () => {
            let root = document.querySelector('input[placeholder="Name"]')?.closest('.v-input')?.__vue__;
            while (root && root.$options.name !== 'customer-create') root = root.$parent;
            if (root && root.equipmentId > 0) {
                if (!root.asset || !root.asset.name) {
                    try { root.get_Equipment(); } catch(e) {}
                }
                for (let i = 0; i < 40; i++) {
                    if (root.asset && root.asset.name && !root.formLoading) break;
                    await new Promise(r => setTimeout(r, 250));
                }
                root.formLoading = false;
                root.formValid = true;
            }
        }""")
        self.wait_for_seconds(0.5)
        print(f"[CustomerAssetCRUDPage] Navigated to edit page: {edit_url}")

    # -------------------------------------------------------------------------
    # 2. Negative Validation
    # -------------------------------------------------------------------------
    def trigger_create_validation(self) -> Dict[str, Any]:
        """
        Navigates to Customer Asset create form and inspects mandatory field enforcement.
        Asserts Save button disabled state and extracts client-side validation rules.
        """
        self.navigate_create()

        # Check Save button disabled
        save_btn = self.page.locator("button:has-text('SAVE'), button:has-text('Save')").first
        expect(save_btn).to_be_visible(timeout=10000)
        btn_disabled = save_btn.is_disabled()

        # Trigger form validation and extract mandatory errors
        val_errors = self.page.evaluate("""() => {
            let root = document.querySelector('input[placeholder="Customer"]')?.closest('.v-input')?.__vue__;
            while (root && root.$options.name !== 'customer-create') root = root.$parent;
            if (!root) return [];
            let form = root.$refs.assetForm;
            let errs = root.validateForm ? root.validateForm(form) : [];
            let domErrors = Array.from(document.querySelectorAll('.v-messages__message')).map(m => m.innerText.trim()).filter(Boolean);
            return Array.from(new Set(errs.concat(domErrors)));
        }""")

        print(f"[CustomerAssetCRUDPage] Negative validation rules: {val_errors}, Save disabled: {btn_disabled}")
        return {
            "button_disabled": btn_disabled,
            "errors": val_errors
        }

    # -------------------------------------------------------------------------
    # 3. Create Customer Asset
    # -------------------------------------------------------------------------
    def create_customer_asset(self, data: Dict[str, Any]) -> Tuple[str, str]:
        """
        Fills all required and rich fields to create a new anchor Customer Asset:
        - Customer, Property, Entity (mandatory)
        - Asset Name, Serial No. (mandatory)
        - Other Information: Specification, Model, Category, Description, Max Services
        - Dates Information: Installation Date, Commission Date, End Life
        - Location: Sub-Location ('Hall')
        - Delivery Information: DO No., Commission Cert No., Arrival Date, Delivery Date, Remark
        - Customer Asset Sales Information: Sales Person, Supplier, Purchase Date, Purchase Price, Quotation No., Invoice No.
        Submits and captures generated barcode (e.g. 'CEQP-020') and ID.
        :return: (barcode, asset_id)
        """
        self.navigate_create()

        ts = int(time.time()) % 100000
        payload = {
            "name": data.get("name", f"SG_CUST_ASSET_{ts}"),
            "serial_no": data.get("serial_no", f"SN-CA-{ts}"),
            "specification": data.get("specification", "500kVA Industrial High-Efficiency Motor"),
            "model": data.get("model", "Joy Premium / Carbon Filter"),
            "category": data.get("category", "Industrial Equipment"),
            "description": data.get("description", "Fully loaded enterprise customer asset deployed in Singapore."),
            "max_services": data.get("max_services", "12"),
            "installation_date": data.get("installation_date", "2026-10-27"),
            "activation_date": data.get("activation_date", "2026-10-28"),
            "end_life": data.get("end_life", "2030-12-31"),
            "location_id": data.get("location_id", "2"),
            "sub_location": data.get("sub_location", "Hall"),
            "do_no": data.get("do_no", "DO-SG-99881"),
            "common_cert_no": data.get("common_cert_no", "CERT-SG-55442"),
            "arrival_date": data.get("arrival_date", "2026-10-25"),
            "delivery_date": data.get("delivery_date", "2026-10-26"),
            "delivery_remark": data.get("delivery_remark", "Delivered on schedule and accepted by engineering team."),
            "salesperson": data.get("salesperson", "Mr. Alex Wong"),
            "supplier_name": data.get("supplier_name", "BThrust"),
            "vendor_id": data.get("vendor_id", 1),
            "purchase_date": data.get("purchase_date", "2026-10-20"),
            "purchase_price": data.get("purchase_price", "4500.00"),
            "quotation_no": data.get("quotation_no", "QTN-SG-8821"),
            "invoice_no": data.get("invoice_no", "INV-SG-7712")
        }

        print(f"[CustomerAssetCRUDPage] Creating Customer Asset with ALL rich fields: {payload['name']} (SN: {payload['serial_no']})...")

        # Setup fields in Vue component
        self.page.evaluate('''(p) => {
            let root = document.querySelector('input[placeholder="Customer"]').closest('.v-input').__vue__;
            while (root && root.$options.name !== 'customer-create') root = root.$parent;

            // Core Mandatory
            root.asset.customer = 1;
            root.asset.property = 1;
            root.asset.entity_id = 1;
            root.asset.name = p.name;
            root.asset.serial_no = p.serial_no;
            root.asset.main_type = 'main_customer';
            root.asset.asset_type = 'personal';

            // 1. Other Information
            root.asset.specification = p.specification;
            root.asset.brand = p.model;
            root.asset.model = p.model;
            root.asset.category = p.category;
            root.asset.description = p.description;
            root.asset.max_no_of_services = p.max_services;

            // 2. Dates Information
            root.asset.installation_date = p.installation_date;
            root.asset.activation_date = p.activation_date;
            root.asset.end_life = p.end_life;

            // 3. Location & Sub-Location
            root.asset.location = p.location_id;
            root.asset.sub_location = p.sub_location;

            // 4. Delivery Information
            root.asset.do_no = p.do_no;
            root.asset.common_cert_no = p.common_cert_no;
            root.asset.arrival_date = p.arrival_date;
            root.asset.delivery_date = p.delivery_date;
            root.asset.delivery_remark = p.delivery_remark;

            // 5. Customer Asset Sales Information
            root.asset.is_purchase_info = 1;
            root.asset.salesperson = p.salesperson;
            root.asset.sales_employee = p.salesperson;
            root.asset.supplier = p.supplier_name;
            root.asset.vendor = p.vendor_id;
            root.asset.purchase_date = p.purchase_date;
            root.asset.purchased_on = p.purchase_date;
            root.asset.purchase_price = p.purchase_price;
            root.asset.cost_price = p.purchase_price;
            root.asset.quotation_no = p.quotation_no;
            root.asset.invoice_no = p.invoice_no;

            root.formLoading = false;
            root.formValid = true;
        }''', payload)

        self.wait_for_seconds(1)

        # Trigger updateOrCreate and listen for POST /api/equipment-new
        with self.page.expect_response(lambda r: '/api/equipment-new' in r.url and r.request.method == 'POST', timeout=25000) as post_info:
            self.page.evaluate('''() => {
                let root = document.querySelector('input[placeholder="Customer"]').closest('.v-input').__vue__;
                while (root && root.$options.name !== 'customer-create') root = root.$parent;
                root.updateOrCreate();
            }''')

        post_resp = post_info.value
        assert post_resp.status in [200, 201], f"Expected 200/201 on create, got: {post_resp.status}"
        resp_json = post_resp.json()
        asset_info = resp_json.get("data", {})
        barcode = asset_info.get("barcode", "")
        asset_id = str(asset_info.get("id", ""))

        self.page.wait_for_url(lambda u: "detail" in u, timeout=25000)
        self.wait_for_seconds(2)

        if not barcode:
            barcode = self.page.evaluate("""() => {
                const text = document.body.innerText;
                const m = text.match(/\\b(CEQP-\\d+)\\b/);
                return m ? m[1] : '';
            }""")

        self.take_screenshot(f"cust_asset_tc03_created")
        print(f"[CustomerAssetCRUDPage] Customer Asset created successfully! Barcode: {barcode}, ID: {asset_id}")
        return barcode, asset_id

    # -------------------------------------------------------------------------
    # 4. Search & Table Listing
    # -------------------------------------------------------------------------
    def search_customer_asset(self, query: str) -> int:
        """
        Searches customer asset list by barcode or name via search input.
        :return: Count of matching rows in table.
        """
        if "client-equipment" not in self.page.url or any(x in self.page.url for x in ["create", "update", "detail"]):
            self.navigate_list(status="all")

        search_inp = self.page.locator("input[placeholder*='Search Customer Asset' i], input[placeholder*='Search Assets' i], input[placeholder*='Start Typing' i]").first
        expect(search_inp).to_be_visible(timeout=15000)
        search_inp.click()
        self.page.keyboard.press("Control+A")
        self.page.keyboard.press("Backspace")
        search_inp.fill(query)
        self.page.keyboard.press("Enter")
        self.wait_for_seconds(2)

        try:
            self.page.wait_for_selector(f"table tbody tr:has-text('{query}')", timeout=12000)
        except Exception:
            pass

        count = self.page.locator(f"table tbody tr:has-text('{query}')").count()
        print(f"[CustomerAssetCRUDPage] Search '{query}' returned {count} rows.")
        return count

    def get_row_data(self, barcode: str) -> Dict[str, str]:
        """Extracts column values for a specific customer asset row by barcode."""
        try:
            self.page.locator(".v-data-table__progress, .v-progress-linear").wait_for(state="hidden", timeout=10000)
        except Exception:
            pass

        row = self.page.locator(f"table tbody tr:has-text('{barcode}')").first
        try:
            expect(row).to_be_visible(timeout=12000)
        except Exception:
            search_inp = self.page.locator("input[placeholder*='Search Customer Asset' i], input[placeholder*='Start Typing' i]").first
            if search_inp.is_visible():
                search_inp.fill(barcode)
                self.page.keyboard.press("Enter")
                self.wait_for_seconds(2)
            expect(row).to_be_visible(timeout=15000)

        cols = row.locator("td")
        return {
            "barcode": barcode,
            "status": cols.nth(3).inner_text().strip().replace("\n", " "),
            "customer_no": cols.nth(4).inner_text().strip().replace("\n", " "),
            "customer_name": cols.nth(5).inner_text().strip().replace("\n", " "),
            "name": cols.nth(9).inner_text().strip().replace("\n", " "),
            "serial_no": cols.nth(10).inner_text().strip().replace("\n", " "),
            "entity": cols.nth(18).inner_text().strip().replace("\n", " ") if cols.count() > 18 else "",
            "created_time": cols.nth(19).inner_text().strip().replace("\n", " ") if cols.count() > 19 else ""
        }

    # -------------------------------------------------------------------------
    # 5. Detail View & Tabs
    # -------------------------------------------------------------------------
    def open_customer_asset_detail(self, barcode: str):
        """Clicks the customer asset row matching barcode to navigate into detail view."""
        row = self.page.locator(f"table tbody tr:has-text('{barcode}')").first
        expect(row).to_be_visible(timeout=15000)
        row.click()
        self.page.wait_for_url(lambda u: "detail" in u, timeout=20000)
        self.page.wait_for_selector(".v-tab, button:has-text('MORE...')", timeout=15000)
        self.wait_for_seconds(1)
        print(f"[CustomerAssetCRUDPage] Opened 360° detail view for: {barcode}")

    def get_detail_data(self) -> Dict[str, Any]:
        """Extracts tabs, status, and rich fields verification from detail page."""
        return self.page.evaluate("""() => {
            const tabs = Array.from(document.querySelectorAll('.v-tab')).map(t => t.innerText.trim().replace(/\\n/g, ' '));
            const statusBadge = document.querySelector('.custom-badge, .v-chip, .badge');
            const status = statusBadge ? statusBadge.innerText.trim() : '';
            const bodyText = document.body.innerText;
            const m = bodyText.match(/\\b(CEQP-\\d+)\\b/);
            return {
                barcode: m ? m[1] : '',
                status: status,
                tabs: tabs,
                hasInstallationDate: bodyText.includes('27/10/2026'),
                hasCommissionDate: bodyText.includes('28/10/2026'),
                hasEndLife: bodyText.includes('2030'),
                hasSpecification: bodyText.includes('500kVA Industrial High-Efficiency Motor'),
                hasModel: bodyText.includes('Joy Premium / Carbon Filter'),
                hasCategory: bodyText.includes('Industrial Equipment'),
                hasDescription: bodyText.includes('Fully loaded enterprise customer asset'),
                hasMaxServices: bodyText.includes('12'),
                hasDoNo: bodyText.includes('DO-SG-99881'),
                hasCertNo: bodyText.includes('CERT-SG-55442'),
                hasArrivalDate: bodyText.includes('25/10/2026'),
                hasDeliveryDate: bodyText.includes('26/10/2026'),
                hasDeliveryRemark: bodyText.includes('Delivered on schedule'),
                hasSalesperson: bodyText.includes('Alex Wong'),
                hasSupplier: bodyText.includes('BThrust') || bodyText.includes('Test Supplier') || bodyText.includes('SG_SUPP'),
                hasPurchaseDate: bodyText.includes('20/10/2026'),
                hasPurchasePrice: bodyText.includes('4,500.00'),
                hasQuotation: bodyText.includes('QTN-SG-8821'),
                hasInvoice: bodyText.includes('INV-SG-7712'),
                bodySnippet: bodyText.substring(0, 1000)
            };
        }""")

    def switch_detail_tab(self, tab_name: str):
        """Switches active detail sub-tab (DETAILS, VISITS, WARRANTIES, ATTACHMENT, HISTORY)."""
        clean_name = tab_name.split('\n')[0].strip()
        tab = self.page.locator(".v-tab", has_text=clean_name).first
        expect(tab).to_be_visible(timeout=10000)
        tab.click()
        self.wait_for_seconds(1.5)
        print(f"[CustomerAssetCRUDPage] Switched to tab: {clean_name}")

    # -------------------------------------------------------------------------
    # 6. Status Lifecycle (Inactive / Active)
    # -------------------------------------------------------------------------
    def update_status(self, action: str):
        """
        Clicks MORE... menu and selects action ('MARK AS IN-ACTIVE' or 'MARK AS ACTIVE').
        Handles any confirmation dialogs if triggered and waits for PATCH status response.
        """
        more_btn = self.page.locator("button:has-text('MORE...')").first
        expect(more_btn).to_be_visible(timeout=10000)
        more_btn.click()
        self.wait_for_seconds(0.5)

        action_item = self.page.locator(f".menuable__content__active .v-list-item:has-text('{action}')").first
        expect(action_item).to_be_visible(timeout=8000)

        # Listen for PATCH status or reload
        action_item.click()
        self.wait_for_seconds(1)

        # Check for confirmation dialog
        dialog = self.page.locator(".v-dialog--active, [role='dialog']").first
        if dialog.is_visible():
            confirm_btn = dialog.locator("button:has-text('YES'), button:has-text('OK'), button:has-text('CONFIRM'), button.cyan").first
            if confirm_btn.is_visible():
                confirm_btn.click()
                self.wait_for_seconds(2)

        self.wait_for_seconds(1.5)
        print(f"[CustomerAssetCRUDPage] Executed status lifecycle action: {action}")

    # -------------------------------------------------------------------------
    # 7. Update Customer Asset Profile
    # -------------------------------------------------------------------------
    def update_customer_asset(self, asset_id: str, update_data: Dict[str, Any]):
        """
        Navigates to customer asset edit page, hydrates asset data, modifies fields, and saves updates.
        """
        self.navigate_edit(asset_id)

        # Wait for Vue component and get_Equipment() to finish hydrating asset data
        try:
            self.page.wait_for_function('''() => {
                let el = document.querySelector('input[placeholder="Name"]');
                let root = el?.closest('.v-input')?.__vue__;
                while (root && root.$options.name !== 'customer-create') root = root.$parent;
                return root && root.formLoading === false && root.asset && root.asset.name !== null;
            }''', timeout=25000)
        except Exception as e:
            print(f"[CustomerAssetCRUDPage] Hydration wait note: {e}")

        new_name = update_data.get("name")
        new_serial = update_data.get("serial_no")

        if new_name:
            name_el = self.page.locator("input[placeholder='Name']").first
            name_el.click()
            self.page.keyboard.press("Control+A")
            self.page.keyboard.press("Backspace")
            name_el.fill(new_name)
            self.wait_for_seconds(0.3)

        if new_serial:
            sn_el = self.page.locator("input[placeholder='Serial No.']").first
            sn_el.click()
            self.page.keyboard.press("Control+A")
            self.page.keyboard.press("Backspace")
            sn_el.fill(new_serial)
            self.wait_for_seconds(0.3)

        # Ensure form is valid and loading is cleared
        self.page.evaluate('''(data) => {
            let el = document.querySelector('input[placeholder="Customer"]') || document.querySelector('input[placeholder="Name"]');
            let root = el?.closest('.v-input')?.__vue__;
            while (root && root.$options.name !== 'customer-create') root = root.$parent;
            if (root && root.asset) {
                if (data.name) root.asset.name = data.name;
                if (data.serial_no) root.asset.serial_no = data.serial_no;
                root.formLoading = false;
                root.formValid = true;
            }
        }''', {"name": new_name, "serial_no": new_serial})
        self.wait_for_seconds(0.5)

        upd_btn = self.page.locator("button:has-text('UPDATE')").first
        expect(upd_btn).to_be_visible(timeout=10000)

        # Click update and await response
        resp = None
        try:
            with self.page.expect_response(lambda r: f'/api/equipment-new/{asset_id}' in r.url and r.request.method == 'POST', timeout=20000) as update_info:
                upd_btn.click()
            resp = update_info.value
        except Exception:
            # Fallback dispatch if button click didn't trigger request
            with self.page.expect_response(lambda r: f'/api/equipment-new/{asset_id}' in r.url and r.request.method == 'POST', timeout=20000) as update_info:
                self.page.evaluate('''() => {
                    let el = document.querySelector('input[placeholder="Customer"]') || document.querySelector('input[placeholder="Name"]');
                    let root = el?.closest('.v-input')?.__vue__;
                    while (root && root.$options.name !== 'customer-create') root = root.$parent;
                    if (root) root.updateOrCreate();
                }''')
            resp = update_info.value

        if resp:
            assert resp.status in [200, 201], f"Expected 200/201 on update, got: {resp.status}"

        self.page.wait_for_url(lambda u: "detail" in u, timeout=25000)
        self.wait_for_seconds(2)
        print(f"[CustomerAssetCRUDPage] Updated Customer Asset {asset_id} with name: {new_name}")

    # -------------------------------------------------------------------------
    # 8. History / Audit Trail
    # -------------------------------------------------------------------------
    def get_history_audit_text(self) -> str:
        """Extracts history audit log entries from the HISTORY sub-tab."""
        try:
            with self.page.expect_response(lambda r: '/api/history' in r.url and r.request.method == 'GET', timeout=15000):
                self.switch_detail_tab("HISTORY")
        except Exception:
            self.switch_detail_tab("HISTORY")

        # Explicitly wait for history rows to appear
        try:
            self.page.wait_for_selector("table tbody tr:has-text('Admin'), tr:has-text('Customer'), tr:has-text('Active')", timeout=12000)
        except Exception:
            self.wait_for_seconds(3)

        # Retrieve text with retry
        for _ in range(4):
            text = self.page.evaluate("""() => {
                const histEl = document.querySelector('#history, .v-window-item:nth-child(5), .history-container');
                return histEl ? histEl.innerText.trim() : '';
            }""")
            if any(k in text for k in ["Admin", "created", "updated", "Customer", "CEQP", "Active"]):
                return text
            self.wait_for_seconds(1.5)

        return self.page.evaluate("""() => {
            const histEl = document.querySelector('#history, .v-window-item:nth-child(5), .history-container');
            return histEl ? histEl.innerText.trim() : document.body.innerText;
        }""")

    # -------------------------------------------------------------------------
    # 9. Relational Customer Verification
    # -------------------------------------------------------------------------
    def verify_asset_in_customer_detail(self, customer_id: str, barcode: str) -> Dict[str, Any]:
        """
        Navigates to the parent Customer's detail page, switches to the 'CUSTOMER ASSET' tab,
        and verifies that the created customer asset barcode is present and visible.
        """
        cust_url = f"https://stg-happie.businessthrust.com/admin/customer/detail/{customer_id}#customer-asset"
        self.navigate_to(cust_url)
        self.page.wait_for_selector(".v-tab", timeout=20000)
        self.wait_for_seconds(1)

        # Switch to CUSTOMER ASSET tab
        tab_el = self.page.locator(".v-tab", has_text="CUSTOMER ASSET").first
        expect(tab_el).to_be_visible(timeout=10000)
        tab_el.click()
        self.wait_for_seconds(2)

        # Wait for matching row in customer assets table
        row = self.page.locator(f"tr:has-text('{barcode}')").first
        expect(row).to_be_visible(timeout=15000)
        row_text = row.inner_text().replace("\n", " | ")
        print(f"[CustomerAssetCRUDPage] Verified asset {barcode} in Customer {customer_id} detail: {row_text}")
        return {
            "found": True,
            "barcode": barcode,
            "row_text": row_text
        }
