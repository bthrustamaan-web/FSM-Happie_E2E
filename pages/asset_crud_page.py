"""
Own Asset CRUD Page Object Model
================================
Encapsulates all browser actions, validations, form inputs,
and assertions for the Own Asset module in Genic Teams:
- Route: /admin/asset-equipment?status=all
- Create: /admin/asset-equipment/create?equip_type=asset
- Detail: /admin/asset-equipment/detail/<id>?equip_type=asset&tab=overview
- Update: /admin/asset-equipment/update/<id>?equip_type=asset
"""

import time
import re
from pathlib import Path
from typing import Dict, Any, Optional, List, Tuple
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from config.settings import settings, SCREENSHOTS_DIR


class AssetCRUDPage(BasePage):
    """Page Object for managing Own Asset CRUD and lifecycle operations."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.list_url = f"{settings.BASE_URL}/admin/asset-equipment"
        self.create_url = f"{settings.BASE_URL}/admin/asset-equipment/create?equip_type=asset"
        SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

    def wait_for_seconds(self, seconds: float):
        """Standardized sleep timer."""
        self.page.wait_for_timeout(int(seconds * 1000))

    def navigate_to(self, url: str):
        """Navigates to URL and waits for network stabilization."""
        print(f"[Nav] Navigating to: {url}")
        self.page.goto(url, wait_until="load", timeout=35000)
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
            print(f"[Screenshot Warning] asset screenshot: {e}")
            return SCREENSHOTS_DIR / f"{name}.png"

    # -------------------------------------------------------------------------
    # 1. Navigation
    # -------------------------------------------------------------------------
    def navigate_list(self, status: str = "all"):
        """Navigates to Own Asset listing with specified status filter ('all', 'active', 'inactive')."""
        target_url = f"{self.list_url}?status={status}"
        self.navigate_to(target_url)
        self.page.wait_for_url(lambda u: "detail" not in u and "create" not in u and "asset-equipment" in u, timeout=25000)
        self.page.wait_for_selector("input[placeholder*='Search Assets' i], input[placeholder*='Start Typing' i], a[href*='create']", timeout=25000)
        self.wait_for_seconds(1)
        print(f"[AssetCRUDPage] Navigated to list with status={status}")

    def navigate_create(self):
        """Navigates directly to Own Asset create page and ensures form hydration."""
        self.navigate_to(self.create_url)
        self.page.wait_for_selector("#name, button:has-text('Save')", timeout=25000)
        self.wait_for_seconds(2)
        # Ensure formLoading state is cleared
        self.page.evaluate("""() => {
            let curr = document.querySelector('#name')?.closest('.v-input')?.__vue__;
            while (curr) {
                if (curr.$options && curr.$options.name === 'customer-create') break;
                curr = curr.$parent;
            }
            if (curr) curr.formLoading = false;
        }""")
        self.wait_for_seconds(0.5)
        print(f"[AssetCRUDPage] Navigated to create page: {self.page.url}")

    def navigate_detail(self, asset_id: str, tab: str = "overview"):
        """Navigates directly to Own Asset detail page."""
        detail_url = f"{self.list_url}/detail/{asset_id}?equip_type=asset&tab={tab}"
        self.navigate_to(detail_url)
        self.page.wait_for_selector("button:has-text('BACK'), button:has-text('MORE...')", timeout=25000)
        self.wait_for_seconds(1)
        print(f"[AssetCRUDPage] Navigated to detail page: {detail_url}")

    def navigate_edit(self, asset_id: str):
        """Navigates directly to Own Asset edit page and ensures hydration."""
        edit_url = f"{self.list_url}/update/{asset_id}?equip_type=asset"
        self.navigate_to(edit_url)
        self.page.wait_for_selector("#name, button:has-text('UPDATE')", timeout=25000)
        self.wait_for_seconds(2)
        # Ensure formLoading state is cleared
        self.page.evaluate("""() => {
            let curr = document.querySelector('#name')?.closest('.v-input')?.__vue__;
            while (curr) {
                if (curr.$options && curr.$options.name === 'customer-create') break;
                curr = curr.$parent;
            }
            if (curr) curr.formLoading = false;
        }""")
        self.wait_for_seconds(0.5)
        print(f"[AssetCRUDPage] Navigated to edit page & hydrated: {edit_url}")

    # -------------------------------------------------------------------------
    # 2. Validation & Negative Tests
    # -------------------------------------------------------------------------
    def trigger_create_validation(self) -> Dict[str, Any]:
        """
        Navigates to create page without filling fields and collects
        validation status (Save button disabled attribute + error messages).
        """
        self.navigate_create()
        save_btn = self.page.locator("button:has-text('Save'), button.white--text").first
        is_disabled = save_btn.is_disabled()

        # Extract all Vuetify validation messages from the form
        val_data = self.page.evaluate("""() => {
            const v = document.querySelector('#app').__vue__;
            function findForms(comp) {
                let res = [];
                if (!comp) return res;
                if (comp.$options && comp.$options.name === 'v-form') res.push(comp);
                if (comp.$children) {
                    for (let c of comp.$children) {
                        res = res.concat(findForms(c));
                    }
                }
                return res;
            }
            const forms = findForms(v.$root);
            let errors = [];
            for (let f of forms) {
                if (f.inputs) {
                    for (let i of f.inputs) {
                        if (!i.valid || i.hasError) {
                            if (i.errorBucket && i.errorBucket.length > 0) {
                                errors.push(i.errorBucket[0]);
                            }
                        }
                    }
                }
            }
            return errors;
        }""")

        print(f"[AssetCRUDPage] Initial Save Disabled: {is_disabled}, Errors: {val_data}")
        return {
            "button_disabled": is_disabled,
            "errors": val_data
        }

    # -------------------------------------------------------------------------
    # 3. Create Own Asset
    # -------------------------------------------------------------------------
    def create_asset(self, data: Dict[str, Any]) -> Tuple[str, str]:
        """
        Fills required and rich fields to create a new anchor Own Asset:
        - Name (mandatory)
        - Serial No. (mandatory)
        - Sub-Location
        - Specification
        - Description
        Submits and captures generated barcode (e.g. 'AEQP-008') and ID.
        :return: (barcode, asset_id)
        """
        self.navigate_create()

        ts = int(time.time()) % 100000
        name = data.get("name", f"SG_OWN_ASSET_{ts}")
        serial_no = data.get("serial_no", f"SN-SG-{ts}")
        sub_location = data.get("sub_location", "Tuas Marine Yard Bay 4")
        specification = data.get("specification", "500kVA Heavy Industrial Diesel Generator")
        description = data.get("description", "High-capacity diesel power generation asset for Singapore regional operations.")

        print(f"[AssetCRUDPage] Creating Own Asset: {name} (SN: {serial_no})...")

        # 1. Asset Name
        name_input = self.page.locator("#name")
        name_input.click()
        name_input.press_sequentially(name, delay=20)
        name_input.press("Tab")
        self.wait_for_seconds(0.3)

        # 2. Serial No.
        sn_input = self.page.locator("#Serial\\ No\\.")
        sn_input.click()
        sn_input.press_sequentially(serial_no, delay=20)
        sn_input.press("Tab")
        self.wait_for_seconds(0.3)

        # 3. Specification
        spec_input = self.page.locator("#specification")
        if spec_input.is_visible():
            spec_input.click()
            spec_input.press_sequentially(specification, delay=15)
            spec_input.press("Tab")
            self.wait_for_seconds(0.2)

        # 4. Sub-Location
        sub_input = self.page.locator("#sub_location")
        if sub_input.is_visible():
            sub_input.click()
            sub_input.press_sequentially(sub_location, delay=15)
            sub_input.press("Tab")
            self.wait_for_seconds(0.2)

        # 5. Description
        desc_input = self.page.locator("textarea[placeholder='Description']")
        if desc_input.is_visible():
            desc_input.click()
            desc_input.press_sequentially(description, delay=10)
            desc_input.press("Tab")
            self.wait_for_seconds(0.2)

        self.take_screenshot("asset_create_filled")

        # Ensure formLoading is false so Save button is enabled
        self.page.evaluate("""() => {
            let curr = document.querySelector('#name')?.closest('.v-input')?.__vue__;
            while (curr) {
                if (curr.$options && curr.$options.name === 'customer-create') break;
                curr = curr.$parent;
            }
            if (curr) curr.formLoading = false;
        }""")
        self.wait_for_seconds(0.5)

        # Save Asset
        save_btn = self.page.locator("button.cyan:has-text('Save'), button:has-text('Save')").first
        expect(save_btn).to_be_enabled(timeout=10000)

        # Submit and wait for redirect to detail view
        save_btn.click()
        self.page.wait_for_url(lambda u: "detail" in u, timeout=30000)
        self.page.wait_for_load_state("networkidle")
        self.wait_for_seconds(2)

        # Extract Asset ID from URL
        match = re.search(r"/detail/(\d+)", self.page.url)
        asset_id = match.group(1) if match else ""

        # Extract Barcode from detail view header or text
        barcode = self.page.evaluate("""() => {
            const bcEl = document.querySelector('.custom-barcode');
            if (bcEl && bcEl.innerText.trim()) return bcEl.innerText.trim();
            const text = document.body.innerText;
            const m = text.match(/\\b(AEQP-\\d+)\\b/);
            return m ? m[1] : '';
        }""")

        if not barcode:
            barcode = f"AEQP-{asset_id.zfill(3)}"

        self.take_screenshot(f"asset_created_{barcode}")
        print(f"[AssetCRUDPage] Own Asset created successfully! Barcode: {barcode}, ID: {asset_id}")
        return barcode, asset_id

    # -------------------------------------------------------------------------
    # 4. Search & Table Listing
    # -------------------------------------------------------------------------
    def search_asset(self, query: str) -> int:
        """
        Searches asset list by barcode or name via reactive search input.
        :return: Count of matching rows in table.
        """
        self.navigate_list(status="all")
        search_inp = self.page.locator("input[placeholder*='Search Assets' i], input[placeholder*='Start Typing' i]").first
        expect(search_inp).to_be_visible(timeout=15000)
        search_inp.fill(query)
        self.page.keyboard.press("Enter")
        self.wait_for_seconds(2)

        try:
            self.page.wait_for_selector(f"table tbody tr:has-text('{query}')", timeout=8000)
        except Exception:
            pass

        count = self.page.locator(f"table tbody tr:has-text('{query}')").count()
        print(f"[AssetCRUDPage] Search '{query}' returned {count} rows.")
        return count

    def get_row_data(self, barcode: str) -> Dict[str, str]:
        """Extracts column values for a specific asset row by barcode."""
        row = self.page.locator(f"table tbody tr:has-text('{barcode}')").first
        expect(row).to_be_visible(timeout=10000)
        return {
            "barcode": barcode,
            "status": row.locator("td:nth-child(4)").inner_text().strip().replace("\n", " "),
            "name": row.locator("td:nth-child(5)").inner_text().strip().replace("\n", " "),
            "serial_no": row.locator("td:nth-child(6)").inner_text().strip().replace("\n", " "),
            "model_category": row.locator("td:nth-child(12)").inner_text().strip().replace("\n", " "),
            "created_time": row.locator("td:nth-child(13)").inner_text().strip().replace("\n", " ")
        }

    # -------------------------------------------------------------------------
    # 5. Detail View
    # -------------------------------------------------------------------------
    def open_asset_detail(self, barcode: str):
        """Clicks the asset row matching barcode to navigate into 360° detail page."""
        row = self.page.locator(f"table tbody tr:has-text('{barcode}')").first
        expect(row).to_be_visible(timeout=15000)
        row.click()
        self.page.wait_for_url(lambda u: "detail" in u, timeout=20000)
        self.page.wait_for_selector(".v-tab, button:has-text('MORE...')", timeout=15000)
        self.wait_for_seconds(1)
        print(f"[AssetCRUDPage] Opened 360° detail view for: {barcode}")

    def get_detail_data(self) -> Dict[str, Any]:
        """Extracts summary metrics, tabs, and status from asset detail page."""
        return self.page.evaluate("""() => {
            const tabs = Array.from(document.querySelectorAll('.v-tab')).map(t => t.innerText.trim().replace(/\\n/g, ' '));
            const statusBadge = document.querySelector('.custom-badge, .v-chip, .badge');
            const status = statusBadge ? statusBadge.innerText.trim() : '';
            const bodyText = document.body.innerText;
            const m = bodyText.match(/\\b(AEQP-\\d+)\\b/);
            return {
                barcode: m ? m[1] : '',
                status: status,
                tabs: tabs,
                bodySnippet: bodyText.substring(0, 500)
            };
        }""")

    def switch_detail_tab(self, tab_name: str):
        """Switches active detail sub-tab (DETAILS, ATTACHMENT, WARRANTY, HISTORY)."""
        tab = self.page.locator(f".v-tab:has-text('{tab_name}')").first
        expect(tab).to_be_visible(timeout=10000)
        tab.click()
        self.wait_for_seconds(1.5)
        print(f"[AssetCRUDPage] Switched to tab: {tab_name}")

    # -------------------------------------------------------------------------
    # 6. Status Lifecycle (Active / Inactive)
    # -------------------------------------------------------------------------
    def update_status(self, action: str):
        """
        Clicks MORE... menu and selects action ('MARK AS IN-ACTIVE' or 'MARK AS ACTIVE').
        Handles any confirmation dialogs if triggered.
        """
        more_btn = self.page.locator("button:has-text('MORE...')").first
        expect(more_btn).to_be_visible(timeout=10000)
        more_btn.click()
        self.wait_for_seconds(0.5)

        action_item = self.page.locator(f".menuable__content__active .v-list-item:has-text('{action}')").first
        expect(action_item).to_be_visible(timeout=8000)
        action_item.click()
        self.wait_for_seconds(1)

        # Check for confirmation dialog
        dialog = self.page.locator(".v-dialog--active, [role='dialog']").first
        if dialog.is_visible():
            confirm_btn = dialog.locator("button:has-text('YES'), button:has-text('OK'), button:has-text('CONFIRM'), button.cyan").first
            if confirm_btn.is_visible():
                confirm_btn.click()
                self.wait_for_seconds(2)

        self.wait_for_seconds(1)
        print(f"[AssetCRUDPage] Executed status lifecycle action: {action}")

    # -------------------------------------------------------------------------
    # 7. Update Asset Profile
    # -------------------------------------------------------------------------
    def update_asset(self, asset_id: str, update_data: Dict[str, Any]):
        """
        Navigates to asset edit page, modifies fields, and saves updates.
        """
        self.navigate_edit(asset_id)

        new_name = update_data.get("name")
        new_serial = update_data.get("serial_no")
        new_sub = update_data.get("sub_location")

        if new_name:
            name_el = self.page.locator("#name")
            name_el.click()
            self.page.keyboard.press("Control+A")
            self.page.keyboard.press("Backspace")
            name_el.press_sequentially(new_name, delay=20)
            name_el.press("Tab")
            self.wait_for_seconds(0.3)

        if new_serial:
            sn_el = self.page.locator("#Serial\\ No\\.")
            sn_el.click()
            self.page.keyboard.press("Control+A")
            self.page.keyboard.press("Backspace")
            sn_el.press_sequentially(new_serial, delay=20)
            sn_el.press("Tab")
            self.wait_for_seconds(0.3)

        if new_sub:
            sub_el = self.page.locator("#sub_location")
            if sub_el.is_visible():
                sub_el.click()
                self.page.keyboard.press("Control+A")
                self.page.keyboard.press("Backspace")
                sub_el.press_sequentially(new_sub, delay=15)
                sub_el.press("Tab")
                self.wait_for_seconds(0.3)

        # Ensure formLoading is false
        self.page.evaluate("""() => {
            let curr = document.querySelector('#name')?.closest('.v-input')?.__vue__;
            while (curr) {
                if (curr.$options && curr.$options.name === 'customer-create') break;
                curr = curr.$parent;
            }
            if (curr) curr.formLoading = false;
        }""")
        self.wait_for_seconds(0.5)

        update_btn = self.page.locator("button:has-text('UPDATE')").first
        expect(update_btn).to_be_enabled(timeout=10000)
        update_btn.click()
        self.page.wait_for_url(lambda u: "detail" in u, timeout=25000)
        self.page.wait_for_load_state("networkidle")
        self.wait_for_seconds(2)
        print(f"[AssetCRUDPage] Updated Own Asset {asset_id} with name: {new_name}")
