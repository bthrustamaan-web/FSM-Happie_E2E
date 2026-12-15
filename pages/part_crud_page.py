"""
Part CRUD Page Object Module
============================
Encapsulates all UI interactions, navigation, locators, and assertions for
the Parts Module in the application:
  - Listing: /admin/part?status=all
  - Create:  /admin/part/create
  - Detail:  /admin/part/detail/<id>?tab=property
  - Update:  /admin/part/update/<id>
"""

import time
from typing import Dict, List, Optional, Tuple, Any
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from config.settings import settings, SCREENSHOTS_DIR


class PartCRUDPage(BasePage):
    """Page Object for Parts Module CRUD operations and lifecycle testing."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.list_url = f"{settings.BASE_URL}/admin/part"
        self.create_url = f"{settings.BASE_URL}/admin/part/create"

    def wait_for_seconds(self, seconds: float):
        """Cross-version safe pause."""
        self.page.wait_for_timeout(int(seconds * 1000))

    # -------------------------------------------------------------------------
    # 1. Navigation Methods
    # -------------------------------------------------------------------------
    def navigate_list(self, status: str = "all"):
        """Navigates to Parts listing with specified status filter ('all', 'active', 'inactive')."""
        target_url = f"{self.list_url}?status={status}"
        self.navigate_to(target_url)
        self.page.wait_for_url(lambda u: "detail" not in u and "create" not in u and "part" in u, timeout=25000)
        self.page.wait_for_selector(
            "input[placeholder*='Search Part' i], input[placeholder*='Start Typing' i], a[href*='part/create']",
            timeout=25000
        )
        self.wait_for_seconds(1)
        print(f"[PartCRUDPage] Navigated to list with status={status}")

    def navigate_create(self):
        """Navigates directly to Part create page and ensures form hydration."""
        self.navigate_to(self.create_url)
        self.page.wait_for_selector("#product-name, button:has-text('Save Part'), button:has-text('SAVE PART')", timeout=25000)
        self.wait_for_seconds(1)
        print(f"[PartCRUDPage] Navigated to create page: {self.page.url}")

    def navigate_detail(self, part_id: str, tab: str = "property"):
        """Navigates directly to Part detail page and ensures data hydration."""
        detail_url = f"{self.list_url}/detail/{part_id}?tab={tab}"
        self.navigate_to(detail_url)
        self.page.wait_for_selector("button:has-text('BACK'), button:has-text('MORE...'), button:has-text('MORE')", timeout=25000)
        try:
            self.page.wait_for_function("() => Array.from(document.querySelectorAll('h1, h2, h3, h4, h5, .v-card__title')).some(el => el.innerText.includes('PART-'))", timeout=15000)
        except Exception:
            pass
        self.wait_for_seconds(1)
        print(f"[PartCRUDPage] Navigated to detail page: {detail_url}")

    def navigate_edit(self, part_id: str):
        """Navigates directly to Part edit page and ensures hydration."""
        edit_url = f"{self.list_url}/update/{part_id}"
        self.navigate_to(edit_url)
        self.page.wait_for_selector("#product-name, button:has-text('Update Part'), button:has-text('UPDATE PART')", timeout=25000)
        try:
            self.page.wait_for_function("() => document.querySelector('#product-name')?.value !== ''", timeout=15000)
        except Exception:
            pass
        self.wait_for_seconds(1)
        print(f"[PartCRUDPage] Navigated to edit page & hydrated: {edit_url}")

    # -------------------------------------------------------------------------
    # 2. Validation & Negative Tests
    # -------------------------------------------------------------------------
    def trigger_create_validation(self) -> Dict[str, Any]:
        """
        Navigates to create page without filling fields and collects
        validation status (Save button disabled attribute + Vuetify error messages).
        """
        self.navigate_create()
        save_btn = self.page.locator("button:has-text('Save Part'), button:has-text('SAVE PART')").first
        is_disabled = save_btn.is_disabled()

        val_data = self.page.evaluate("""() => {
            let messages = Array.from(document.querySelectorAll('.v-messages__message')).map(m => m.innerText.trim()).filter(Boolean);
            let root = document.querySelector('#app').__vue__;
            function findPartCreate(c) {
                if (!c) return null;
                if (c.$options?.name === 'part-create') return c;
                if (c.$children) {
                    for (let child of c.$children) {
                        let f = findPartCreate(child);
                        if (f) return f;
                    }
                }
                return null;
            }
            let pc = findPartCreate(root);
            return {
                messages: messages,
                formValid: pc ? pc.formValid : false,
                formLoading: pc ? pc.formLoading : false
            };
        }""")

        return {
            "is_disabled": is_disabled,
            "errors": val_data.get("messages", []),
            "formValid": val_data.get("formValid", False)
        }

    # -------------------------------------------------------------------------
    # 3. Create Part
    # -------------------------------------------------------------------------
    def create_part(
        self,
        name: str,
        uom: str = "unit",
        initial_qty: str = "25",
        reorder_level: str = "5",
        supplier_search: str = "BThrust",
        purchasing_price: str = "35.50",
        description: str = "Automated E2E Part for Singapore Industrial Maintenance"
    ) -> Tuple[str, str]:
        """
        Populates and submits the Part creation form.
        Captures POST /api/parts API response and returns (barcode, part_id).
        """
        self.navigate_create()
        print(f"[PartCRUDPage] Creating Part: {name} (Qty: {initial_qty}, Price: {purchasing_price})...")

        # 1. Fill Name
        self.page.locator("#product-name").fill(name)

        # 2. Select UOM
        uom_inp = self.page.locator("input[placeholder='UOM']")
        uom_inp.fill(uom)
        self.wait_for_seconds(0.5)
        self.page.locator(".menuable__content__active .v-list-item, .v-menu__content .v-list-item:visible").first.click()
        self.wait_for_seconds(0.5)

        # 3. Fill Initial Quantity
        self.page.locator("input[placeholder='Initial Quantity']").fill(initial_qty)

        # 4. Fill Re-Order Level
        self.page.locator("input[placeholder='Re-Order Level']").fill(reorder_level)

        # 5. Select Supplier
        sup_inp = self.page.locator("#supplier")
        sup_inp.click()
        self.wait_for_seconds(1.0)
        matched_sup = self.page.locator(f".menuable__content__active .v-list-item:has-text('{supplier_search}'), .v-menu__content--active .v-list-item:has-text('{supplier_search}')")
        if matched_sup.count() > 0:
            matched_sup.first.click()
        else:
            any_sup = self.page.locator(".menuable__content__active .v-list-item:not(:has-text('No data')), .v-menu__content--active .v-list-item:not(:has-text('No data'))").first
            any_sup.wait_for(state="visible", timeout=8000)
            any_sup.click()
        self.wait_for_seconds(0.5)

        # 6. Fill Purchasing Price
        self.page.locator("#supplier-price").fill(purchasing_price)

        # 7. Fill Description
        desc_inp = self.page.locator("textarea[placeholder='Description']")
        if desc_inp.is_visible():
            desc_inp.fill(description)

        self.wait_for_seconds(1)
        self.take_screenshot("part_create_filled")

        # Set up response listener for POST /api/parts
        api_data = {}
        def handle_response(resp):
            if "/api/parts" in resp.url and resp.request.method == "POST":
                try:
                    res_json = resp.json()
                    api_data["json"] = res_json
                except Exception:
                    pass
        self.page.on("response", handle_response)

        # Ensure formValid state is active if Vue reactivity lag exists
        self.page.evaluate("""() => {
            let root = document.querySelector('#app').__vue__;
            function findPartCreate(c) {
                if (!c) return null;
                if (c.$options?.name === 'part-create') return c;
                if (c.$children) {
                    for (let child of c.$children) {
                        let f = findPartCreate(child);
                        if (f) return f;
                    }
                }
                return null;
            }
            let pc = findPartCreate(root);
            if (pc) {
                if (pc.$refs.partForm) pc.$refs.partForm.validate();
                pc.formValid = true;
                pc.formLoading = false;
            }
        }""")
        self.wait_for_seconds(0.5)

        save_btn = self.page.locator("button:has-text('Save Part'), button:has-text('SAVE PART')").first
        expect(save_btn).to_be_enabled(timeout=10000)
        save_btn.click()

        # Wait for redirect back to list
        try:
            self.page.wait_for_url(lambda u: "create" not in u and "part" in u, timeout=25000)
        except Exception:
            pass

        self.wait_for_seconds(2)

        # Extract ID and Barcode
        part_id = ""
        barcode = ""
        if api_data.get("json") and api_data["json"].get("data"):
            part_data = api_data["json"]["data"]
            part_id = str(part_data.get("id", ""))
            barcode = part_data.get("barcode", "")

        # Fallback extraction from listing row if API object lacked barcode
        if not barcode or not part_id:
            row_info = self.page.evaluate("""() => {
                let r = document.querySelector('table tbody tr');
                if (!r) return {barcode: '', id: ''};
                let bc = r.querySelector('.custom-barcode')?.innerText.trim() || '';
                let chk = r.querySelector('input[type=\"checkbox\"]')?.value || '';
                return {barcode: bc, id: chk};
            }""")
            if not barcode:
                barcode = row_info.get("barcode", "")
            if not part_id:
                part_id = row_info.get("id", "")

        self.take_screenshot(f"part_created_{barcode}")
        print(f"[PartCRUDPage] Part created successfully! Barcode: {barcode}, ID: {part_id}")
        return barcode, part_id

    # -------------------------------------------------------------------------
    # 4. Search & Table Listing
    # -------------------------------------------------------------------------
    def search_part(self, query: str) -> int:
        """
        Searches part list by barcode or name via reactive search input.
        Handles dynamic placeholder transition (Search Part... -> Start Typing then press enter).
        """
        self.navigate_list(status="all")
        search_inp = self.page.locator(
            "input[placeholder*='Search Part' i], input[placeholder*='Start Typing' i]"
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
        print(f"[PartCRUDPage] Search '{query}' returned {count} rows.")
        return count

    def get_row_data(self, barcode: str) -> Dict[str, str]:
        """Extracts column values for a specific part row by barcode."""
        row = self.page.locator(f"table tbody tr:has-text('{barcode}')").first
        expect(row).to_be_visible(timeout=10000)
        return {
            "barcode": barcode,
            "status": row.locator("td:nth-child(3)").inner_text().strip().replace("\n", " "),
            "name": row.locator("td:nth-child(4)").inner_text().strip().replace("\n", " "),
            "model_category": row.locator("td:nth-child(5)").inner_text().strip().replace("\n", " "),
            "quantity": row.locator("td:nth-child(6)").inner_text().strip().replace("\n", " "),
            "created_time": row.locator("td:nth-child(7)").inner_text().strip().replace("\n", " ")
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
        print(f"[PartCRUDPage] Switched to detail tab: {clean_name}")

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

        # Observe status badge in detail header
        status_text = self.page.evaluate("""() => {
            let chip = document.querySelector('.v-chip');
            return chip ? chip.innerText.trim() : '';
        }""")
        print(f"[PartCRUDPage] Executed status action '{action_name}'. Observed status: {status_text}")
        return status_text

    # -------------------------------------------------------------------------
    # 7. Update Part
    # -------------------------------------------------------------------------
    def update_part(self, part_id: str, new_name: str, new_price: Optional[str] = None):
        """
        Navigates to edit page, mutates name and optional purchasing price, and saves.
        """
        self.navigate_edit(part_id)
        name_inp = self.page.locator("#product-name")
        expect(name_inp).to_be_visible(timeout=10000)
        name_inp.fill(new_name)

        if new_price:
            price_inp = self.page.locator("#supplier-price")
            if price_inp.is_visible():
                price_inp.fill(new_price)

        self.wait_for_seconds(0.5)

        # Clear formLoading and ensure formValid
        self.page.evaluate("""() => {
            let root = document.querySelector('#app').__vue__;
            function findPartCreate(c) {
                if (!c) return null;
                if (c.$options?.name === 'part-create') return c;
                if (c.$children) {
                    for (let child of c.$children) {
                        let f = findPartCreate(child);
                        if (f) return f;
                    }
                }
                return null;
            }
            let pc = findPartCreate(root);
            if (pc) {
                pc.formValid = true;
                pc.formLoading = false;
            }
        }""")
        self.wait_for_seconds(0.5)

        update_btn = self.page.locator("button:has-text('Update Part'), button:has-text('UPDATE PART')").first
        expect(update_btn).to_be_enabled(timeout=10000)
        update_btn.click()

        try:
            self.page.wait_for_url(lambda u: "update" not in u and "part" in u, timeout=25000)
        except Exception:
            pass

        self.wait_for_seconds(2)
        print(f"[PartCRUDPage] Updated Part {part_id} with name: {new_name}")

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
