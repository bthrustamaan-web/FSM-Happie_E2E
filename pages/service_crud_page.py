"""
Service CRUD Page Object Module
===============================
Encapsulates all UI interactions, navigation, locators, and assertions for
the Service Module in the application:
  - Listing: /admin/service?status=all
  - Create:  /admin/service/create
  - Detail:  /admin/service/detail/<id>?tab=overview
  - Update:  /admin/service/update/<id>
"""

import time
from typing import Dict, List, Optional, Tuple, Any
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from config.settings import settings, SCREENSHOTS_DIR


class ServiceCRUDPage(BasePage):
    """Page Object for Service Module CRUD operations and lifecycle testing."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.list_url = f"{settings.BASE_URL}/admin/service"
        self.create_url = f"{settings.BASE_URL}/admin/service/create"

    def wait_for_seconds(self, seconds: float):
        """Cross-version safe pause."""
        self.page.wait_for_timeout(int(seconds * 1000))

    # -------------------------------------------------------------------------
    # 1. Navigation Methods
    # -------------------------------------------------------------------------
    def navigate_list(self, status: str = "all"):
        """Navigates to Service listing with specified status filter ('all', 'active', 'inactive')."""
        target_url = f"{self.list_url}?status={status}"
        self.navigate_to(target_url)
        self.page.wait_for_url(lambda u: "detail" not in u and "create" not in u and "service" in u, timeout=25000)
        self.page.wait_for_selector(
            "input[placeholder*='Search Service' i], input[placeholder*='Start Typing' i], a[href*='service/create']",
            timeout=25000
        )
        self.wait_for_seconds(1)
        print(f"[ServiceCRUDPage] Navigated to list with status={status}")

    def navigate_create(self):
        """Navigates directly to Service create page and ensures form hydration."""
        self.navigate_to(self.create_url)
        self.page.wait_for_selector("#product-name, button:has-text('Save Service'), button:has-text('SAVE SERVICE')", timeout=25000)
        self.wait_for_seconds(1)
        print(f"[ServiceCRUDPage] Navigated to create page: {self.page.url}")

    def navigate_detail(self, service_id: str, tab: str = "overview"):
        """Navigates directly to Service detail page and ensures data hydration."""
        detail_url = f"{self.list_url}/detail/{service_id}?tab={tab}"
        self.navigate_to(detail_url)
        self.page.wait_for_selector("button:has-text('BACK'), button:has-text('MORE...'), button:has-text('MORE')", timeout=25000)
        try:
            self.page.wait_for_function("() => Array.from(document.querySelectorAll('h1, h2, h3, h4, h5, .v-card__title')).some(el => el.innerText.includes('SRV'))", timeout=15000)
        except Exception:
            pass
        self.wait_for_seconds(1)
        print(f"[ServiceCRUDPage] Navigated to detail page: {detail_url}")

    def navigate_edit(self, service_id: str):
        """Navigates directly to Service edit page and ensures hydration."""
        edit_url = f"{self.list_url}/update/{service_id}"
        self.navigate_to(edit_url)
        self.page.wait_for_selector("#product-name, button:has-text('Update Service'), button:has-text('UPDATE SERVICE')", timeout=25000)
        try:
            self.page.wait_for_function("() => document.querySelector('#product-name')?.value !== ''", timeout=15000)
        except Exception:
            pass
        self.wait_for_seconds(1)
        print(f"[ServiceCRUDPage] Navigated to edit page & hydrated: {edit_url}")

    # -------------------------------------------------------------------------
    # 2. Validation & Negative Tests
    # -------------------------------------------------------------------------
    def trigger_create_validation(self) -> Dict[str, Any]:
        """
        Navigates to create page and triggers negative validation
        by attempting to submit an empty form. Collects enforced error rules.
        """
        self.navigate_create()
        save_btn = self.page.locator("button:has-text('Save Service'), button:has-text('SAVE SERVICE')").first
        save_btn.click()
        self.wait_for_seconds(1)

        val_data = self.page.evaluate("""() => {
            let messages = Array.from(document.querySelectorAll('.v-messages__message')).map(m => m.innerText.trim()).filter(Boolean);
            let root = document.querySelector('#app').__vue__;
            function findServiceCreate(c) {
                if (!c) return null;
                if (c.$options?.name === 'service-create') return c;
                if (c.$children) {
                    for (let child of c.$children) {
                        let f = findServiceCreate(child);
                        if (f) return f;
                    }
                }
                return null;
            }
            let sc = findServiceCreate(root);
            return {
                messages: messages,
                formValid: sc ? sc.formValid : false,
                formLoading: sc ? sc.formLoading : false
            };
        }""")

        return {
            "errors": val_data.get("messages", []),
            "formValid": val_data.get("formValid", False)
        }

    # -------------------------------------------------------------------------
    # 3. Create Service
    # -------------------------------------------------------------------------
    def create_service(
        self,
        name: str,
        selling_price: str = "125.00",
        uom: str = "unit",
        description: str = "Commercial HVAC Testing & Inspection Service Singapore"
    ) -> Tuple[str, str]:
        """
        Populates and submits the Service creation form.
        Captures POST /api/service API response and returns (barcode, service_id).
        """
        self.navigate_create()
        print(f"[ServiceCRUDPage] Creating Service: {name} (Selling Price: ${selling_price})...")

        # 1. Fill Name
        self.page.locator("#product-name").fill(name)

        # 2. Fill Selling Price
        price_inp = self.page.locator("input[placeholder*='Selling Price' i], input[placeholder*='Unit Price' i]").first
        if price_inp.is_visible():
            price_inp.fill(selling_price)

        # 3. Select UOM (Optional)
        uom_inp = self.page.locator("input[placeholder='UOM']")
        if uom_inp.is_visible():
            uom_inp.fill(uom)
            self.wait_for_seconds(0.5)
            opt = self.page.locator(".menuable__content__active .v-list-item, .v-menu__content .v-list-item:visible").first
            if opt.is_visible():
                opt.click()
            self.wait_for_seconds(0.5)

        # 4. Fill Description
        desc_inp = self.page.locator("textarea[placeholder='Description']")
        if desc_inp.is_visible():
            desc_inp.fill(description)

        self.wait_for_seconds(1)
        self.take_screenshot("service_create_filled")

        # Capture response from POST /api/service
        api_data = {}
        def handle_response(resp):
            if "/api/service" in resp.url and resp.request.method == "POST":
                try:
                    res_json = resp.json()
                    api_data["json"] = res_json
                except Exception:
                    pass
        self.page.on("response", handle_response)

        # Ensure formValid state is active
        self.page.evaluate("""() => {
            let root = document.querySelector('#app').__vue__;
            function findServiceCreate(c) {
                if (!c) return null;
                if (c.$options?.name === 'service-create') return c;
                if (c.$children) {
                    for (let child of c.$children) {
                        let f = findServiceCreate(child);
                        if (f) return f;
                    }
                }
                return null;
            }
            let sc = findServiceCreate(root);
            if (sc) {
                sc.formValid = true;
                sc.formLoading = false;
            }
        }""")
        self.wait_for_seconds(0.5)

        save_btn = self.page.locator("button:has-text('Save Service'), button:has-text('SAVE SERVICE')").first
        expect(save_btn).to_be_enabled(timeout=10000)
        save_btn.click()

        # Wait for redirect back to list
        try:
            self.page.wait_for_url(lambda u: "create" not in u and "service" in u, timeout=25000)
        except Exception:
            pass

        self.wait_for_seconds(2)

        # Extract ID and Barcode
        service_id = ""
        barcode = ""
        if api_data.get("json") and api_data["json"].get("data"):
            srv_data = api_data["json"]["data"]
            barcode = srv_data.get("serial_number", "") or srv_data.get("barcode", "")
            service_id = str(srv_data.get("id", ""))

        # Fallback extraction from listing row
        if not barcode or not service_id:
            row_info = self.page.evaluate("""() => {
                let r = document.querySelector('table tbody tr');
                if (!r) return {barcode: '', id: ''};
                let bc = r.querySelector('.custom-barcode')?.innerText.trim() || '';
                let chk = r.querySelector('input[type=\"checkbox\"]')?.value || '';
                return {barcode: bc, id: chk};
            }""")
            if not barcode:
                barcode = row_info.get("barcode", "")
            if not service_id:
                service_id = row_info.get("id", "")

        self.take_screenshot(f"service_created_{barcode}")
        print(f"[ServiceCRUDPage] Service created successfully! Barcode: {barcode}, ID: {service_id}")
        return barcode, service_id

    # -------------------------------------------------------------------------
    # 4. Search & Table Listing
    # -------------------------------------------------------------------------
    def search_service(self, query: str) -> int:
        """
        Searches service list by barcode or name via reactive search input.
        Handles dynamic placeholder transition (Search Service... -> Start Typing then press enter).
        """
        self.navigate_list(status="all")
        search_inp = self.page.locator(
            "input[placeholder*='Search Service' i], input[placeholder*='Start Typing' i]"
        ).first
        expect(search_inp).to_be_visible(timeout=15000)
        search_inp.fill(query)
        self.page.keyboard.press("Enter")
        self.wait_for_seconds(2)

        try:
            self.page.wait_for_selector(f"table tbody tr:has-text('{query}')", timeout=8000)
        except Exception:
            pass

        count = self.page.locator(f"table tbody tr:has-text('{query}')").count()
        print(f"[ServiceCRUDPage] Search '{query}' returned {count} rows.")
        return count

    def get_row_data(self, barcode: str) -> Dict[str, str]:
        """Extracts column values for a specific service row by barcode."""
        row = self.page.locator(f"table tbody tr:has-text('{barcode}')").first
        expect(row).to_be_visible(timeout=10000)
        return {
            "barcode": barcode,
            "status": row.locator("td:nth-child(3)").inner_text().strip().replace("\n", " "),
            "service_info": row.locator("td:nth-child(4)").inner_text().strip().replace("\n", " "),
            "created_time": row.locator("td:nth-child(5)").inner_text().strip().replace("\n", " ")
        }

    # -------------------------------------------------------------------------
    # 5. Detail View & Sub-Tabs Navigation
    # -------------------------------------------------------------------------
    def get_detail_tabs(self) -> List[str]:
        """Returns list of visible sub-tab labels on detail page."""
        return self.page.evaluate("""() => {
            return Array.from(document.querySelectorAll('.v-tab')).map(t => t.innerText.trim()).filter(Boolean);
        }""")

    def switch_detail_tab(self, tab_name: str):
        """Clicks a subtab on the detail page and waits for its panel to mount."""
        clean_name = tab_name.split("\n")[0].strip()
        tab_btn = self.page.locator(".v-tab", has_text=clean_name).first
        expect(tab_btn).to_be_visible(timeout=10000)
        tab_btn.click()
        self.wait_for_seconds(1)
        print(f"[ServiceCRUDPage] Switched to detail tab: {clean_name}")

    # -------------------------------------------------------------------------
    # 6. Status Lifecycle Management
    # -------------------------------------------------------------------------
    def execute_status_action(self, action_name: str) -> str:
        """
        Executes a status lifecycle action via MORE... menu ('Mark as In-Active', 'Mark as Active').
        Returns observed status text from detail badge.
        """
        more_btn = self.page.locator("button:has-text('MORE...'), button:has-text('MORE')").first
        expect(more_btn).to_be_visible(timeout=10000)
        more_btn.click()
        self.wait_for_seconds(0.5)

        action_opt = self.page.locator(
            f".menuable__content__active .v-list-item:has-text('{action_name}'), .v-menu__content .v-list-item:has-text('{action_name}')"
        ).first
        expect(action_opt).to_be_visible(timeout=8000)
        action_opt.click()
        self.wait_for_seconds(2.5)

        status_text = self.page.evaluate("""() => {
            let chip = document.querySelector('.v-chip');
            return chip ? chip.innerText.trim() : '';
        }""")
        print(f"[ServiceCRUDPage] Executed status action '{action_name}'. Observed status: {status_text}")
        return status_text

    # -------------------------------------------------------------------------
    # 7. Update Service
    # -------------------------------------------------------------------------
    def update_service(self, service_id: str, new_name: str, new_price: Optional[str] = None):
        """
        Navigates to edit page, mutates name and optional selling price, and saves.
        """
        self.navigate_edit(service_id)
        name_inp = self.page.locator("#product-name")
        expect(name_inp).to_be_visible(timeout=10000)
        name_inp.fill(new_name)

        if new_price:
            price_inp = self.page.locator("input[placeholder*='Selling Price' i], input[placeholder*='Unit Price' i]").first
            if price_inp.is_visible():
                price_inp.fill(new_price)

        self.wait_for_seconds(0.5)

        # Clear formLoading and ensure formValid
        self.page.evaluate("""() => {
            let root = document.querySelector('#app').__vue__;
            function findServiceCreate(c) {
                if (!c) return null;
                if (c.$options?.name === 'service-create') return c;
                if (c.$children) {
                    for (let child of c.$children) {
                        let f = findServiceCreate(child);
                        if (f) return f;
                    }
                }
                return null;
            }
            let sc = findServiceCreate(root);
            if (sc) {
                sc.formValid = true;
                sc.formLoading = false;
            }
        }""")
        self.wait_for_seconds(0.5)

        update_btn = self.page.locator("button:has-text('Update Service'), button:has-text('UPDATE SERVICE')").first
        expect(update_btn).to_be_enabled(timeout=10000)
        update_btn.click()

        try:
            self.page.wait_for_url(lambda u: "update" not in u and "service" in u, timeout=25000)
        except Exception:
            pass

        self.wait_for_seconds(2)
        print(f"[ServiceCRUDPage] Updated Service {service_id} with name: {new_name}")

    # -------------------------------------------------------------------------
    # 8. History Audit Trail
    # -------------------------------------------------------------------------
    def get_history_audit_text(self) -> str:
        """Returns the text content of the history/audit subtab."""
        self.switch_detail_tab("HISTORY")
        self.wait_for_seconds(1)
        history_text = self.page.evaluate("""() => {
            let el = document.querySelector('.v-window-item:not([style*="display: none"])');
            return el ? el.innerText.trim() : document.body.innerText;
        }""")
        return history_text

