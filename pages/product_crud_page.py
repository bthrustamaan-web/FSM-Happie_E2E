"""
Product CRUD Page Object Module
===============================
Encapsulates UI interactions for Product module CRUD and Lifecycle operations:
- Create (Route: /admin/product/create, fields: Name, Selling Price, Supplier, Purchasing Price, UOM, Initial Quantity, Re-Order Level)
- Negative Validation (Asserts Save button disabled and 7 mandatory field error messages)
- Read (Listing search, Filter tabs: all/active/inactive, 360° Detail view tabs: OVERVIEW, SUPPLIER, PRICING, ATTACHMENTS, INVENTORY, HISTORY)
- Update (Route: /admin/product/update/<id>, modify product name, description, specifications)
- Status Lifecycle (Mark as In-Active / Mark as Active via MORE... Action menu)
- Relational & Audit Fidelity (Search by barcode/name, verify inventory ledger & history audit trail)
"""

import time
import re
from typing import Dict, Any, List, Optional
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from config.settings import settings


class ProductCRUDPage(BasePage):
    """Page Object for Product full CRUD and lifecycle automation."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.list_url = f"{settings.BASE_URL}/admin/product"
        self.create_url = f"{settings.BASE_URL}/admin/product/create"

    # -------------------------------------------------------------------------
    # 1. Navigation
    # -------------------------------------------------------------------------
    def navigate_list(self, status: str = "all"):
        """Navigates to product listing with specified status filter ('all', 'active', 'inactive')."""
        target_url = f"{self.list_url}?status={status}"
        self.navigate_to(target_url)
        self.page.wait_for_selector("table tbody tr, table", timeout=25000)
        self.wait_for_seconds(1)
        print(f"[ProductCRUDPage] Navigated to list with status={status}")

    def navigate_create(self):
        """Navigates directly to product create page."""
        self.navigate_to(self.create_url)
        self.page.wait_for_selector("#product-name, button:has-text('Save Product')", timeout=25000)
        self.wait_for_seconds(1)
        print(f"[ProductCRUDPage] Navigated to create page: {self.page.url}")

    def navigate_detail(self, product_id: str):
        """Navigates directly to product detail page."""
        detail_url = f"{self.list_url}/detail/{product_id}?tab=overview"
        self.navigate_to(detail_url)
        self.page.wait_for_selector("button:has-text('BACK'), button:has-text('MORE')", timeout=25000)
        self.wait_for_seconds(1)
        print(f"[ProductCRUDPage] Navigated to detail page: {detail_url}")

    def navigate_edit(self, product_id: str):
        """Navigates directly to product edit page and waits for field hydration."""
        edit_url = f"{self.list_url}/update/{product_id}"
        self.navigate_to(edit_url)
        self.page.wait_for_selector("#product-name, button:has-text('UPDATE PRODUCT')", timeout=25000)
        self.page.wait_for_function("() => { const el = document.querySelector('#product-name'); return el && el.value && el.value.length > 0; }", timeout=15000)
        self.wait_for_seconds(1)
        print(f"[ProductCRUDPage] Navigated to edit page & hydrated: {edit_url}")

    # -------------------------------------------------------------------------
    # 2. Validation & Negative Tests
    # -------------------------------------------------------------------------
    def trigger_create_validation(self) -> Dict[str, Any]:
        """
        Navigates to create page without filling fields and collects
        validation status (Save button disabled attribute + error messages).
        """
        self.navigate_create()
        save_btn = self.page.locator("button:has-text('Save Product')")
        is_disabled = save_btn.is_disabled()

        # Extract all Vuetify validation messages
        errors = self.page.evaluate("""() => {
            const v = document.querySelector('.custom-bold-button.text-white').closest('.app-container, #app, body').__vue__;
            function findForm(comp) {
                if (!comp) return null;
                if (comp.$options && comp.$options.name === 'v-form') return comp;
                if (comp.$children) {
                    for (let c of comp.$children) {
                        const f = findForm(c);
                        if (f) return f;
                    }
                }
                return null;
            }
            const form = findForm(v.$root);
            if (!form) {
                return Array.from(document.querySelectorAll('.v-messages__message')).map(e => e.innerText.trim()).filter(Boolean);
            }
            return form.inputs.filter(i => !i.valid || i.hasError).map(i => {
                return i.errorBucket && i.errorBucket.length > 0 ? i.errorBucket[0] : (i.$el.querySelector('input') ? i.$el.querySelector('input').placeholder : 'required field');
            });
        }""")

        print(f"[ProductCRUDPage] Initial Save Disabled: {is_disabled}, Errors: {errors}")
        return {
            "button_disabled": is_disabled,
            "errors": errors
        }

    # -------------------------------------------------------------------------
    # 3. Create Product
    # -------------------------------------------------------------------------
    def create_product(self, data: Dict[str, Any]) -> str:
        """
        Fills all 7 mandatory fields to create a new anchor product:
        - Name (text-input-field with v-model press_sequentially)
        - Selling Price/Unit Price
        - Supplier (autocomplete selection)
        - Purchasing Price
        - UOM (autocomplete dropdown)
        - Initial Quantity
        - Re-Order Level
        Submits and extracts generated barcode (e.g., 'PRD-0101').
        """
        self.navigate_create()

        name = data.get("name", f"SG_AUTO_PROD_{int(time.time()) % 100000}")
        selling_price = str(data.get("selling_price", "299.00"))
        purchasing_price = str(data.get("purchasing_price", "150.00"))
        supplier_name = data.get("supplier", None)
        uom = data.get("uom", "Unit")
        initial_qty = str(data.get("initial_quantity", "50"))
        reorder_level = str(data.get("reorder_level", "10"))
        description = data.get("description", "Automated E2E Product Verification for Singapore Engineering Operations")

        print(f"[ProductCRUDPage] Creating Product: {name} (Price: ${selling_price}, Qty: {initial_qty} {uom})...")

        # 1. Fill input fields via reliable event dispatch
        self.page.evaluate('''({ name, desc, price, cost, qty, reorder }) => {
            function setVal(selector, val) {
                let el = document.querySelector(selector);
                if (!el) return false;
                el.focus();
                el.value = val;
                el.dispatchEvent(new Event('input', { bubbles: true }));
                el.dispatchEvent(new Event('change', { bubbles: true }));
                el.blur();
                return true;
            }
            setVal('#product-name', name);
            if (desc) setVal("textarea[placeholder='Description']", desc);
            setVal("input[placeholder*='Selling Price']", price);
            setVal('#supplier-price', cost);
            setVal("input[placeholder*='Initial Quantity']", qty);
            setVal("input[placeholder*='Re-Order Level']", reorder);
        }''', {
            "name": name,
            "desc": description,
            "price": selling_price,
            "cost": purchasing_price,
            "qty": initial_qty,
            "reorder": reorder_level
        })
        self.wait_for_seconds(0.5)

        # 2. Supplier Selection
        sup_input = self.page.locator("#supplier")
        sup_input.click()
        self.wait_for_seconds(0.8)
        sup_item = self.page.locator(".v-menu__content--active .v-list-item, .menuable__content__active .v-list-item").first
        if supplier_name:
            named_item = self.page.locator(".v-menu__content--active .v-list-item, .menuable__content__active .v-list-item").filter(has_text=supplier_name).first
            if named_item.count() > 0:
                sup_item = named_item
        sup_item.click()
        self.wait_for_seconds(0.4)

        # 3. UOM Selection
        uom_input = self.page.locator("input[placeholder*='UOM']")
        uom_input.click()
        self.wait_for_seconds(0.8)
        uom_item = self.page.locator(".v-menu__content--active .v-list-item, .menuable__content__active .v-list-item").first
        if uom:
            named_uom = self.page.locator(".v-menu__content--active .v-list-item, .menuable__content__active .v-list-item").filter(has_text=uom).first
            if named_uom.count() > 0:
                uom_item = named_uom
        uom_item.click()
        self.wait_for_seconds(0.4)

        # Save Product
        save_btn = self.page.locator("button:has-text('Save Product')")
        expect(save_btn).to_be_enabled(timeout=10000)
        self.take_screenshot("product_create_filled")

        save_btn.click()
        self.wait_for_seconds(4)
        self.page.wait_for_load_state("networkidle")

        # After saving, redirected to listing: /admin/product?status=all
        self.navigate_list(status="all")
        self.page.wait_for_selector("table tbody tr", timeout=15000)

        # Extract generated barcode from first row
        first_row = self.page.locator("table tbody tr").first
        barcode = first_row.locator(".custom-barcode").inner_text().strip()

        self.take_screenshot(f"product_created_{barcode}")
        print(f"[ProductCRUDPage] Product created successfully with barcode: {barcode}")
        return barcode

    # -------------------------------------------------------------------------
    # 4. Search & Table Listing
    # -------------------------------------------------------------------------
    def search_product(self, query: str) -> int:
        """
        Searches product list by barcode or product name via robust JS event dispatch.
        :return: Count of matching rows in table.
        """
        self.page.wait_for_selector("input[placeholder*='Search Product' i], input[placeholder*='Search' i]", timeout=15000)
        self.page.evaluate("""(q) => {
            const inp = document.querySelector('input[placeholder*="Search Product" i], input[placeholder*="Search" i]');
            if (inp) {
                inp.value = q;
                inp.dispatchEvent(new Event('input', { bubbles: true }));
                inp.dispatchEvent(new Event('change', { bubbles: true }));
            }
        }""", query)
        self.page.keyboard.press("Enter")
        self.wait_for_seconds(2)

        count = self.page.locator(f"table tbody tr:has-text('{query}')").count()
        if count == 0:
            count = self.page.locator("table tbody tr.product-listing-row").count()
        print(f"[ProductCRUDPage] Search '{query}' returned {count} rows.")
        return count

    def get_row_data(self, barcode: str) -> Dict[str, str]:
        """Extracts column values for a specific product row by barcode."""
        row = self.page.locator(f"table tbody tr:has-text('{barcode}')").first
        expect(row).to_be_visible(timeout=10000)
        return {
            "barcode": barcode,
            "name": row.locator("td:nth-child(4)").inner_text().strip().replace("\n", " "),
            "info": row.locator("td:nth-child(5)").inner_text().strip().replace("\n", " "),
            "quantity": row.locator("td:nth-child(6)").inner_text().strip().replace("\n", " "),
            "created_time": row.locator("td:nth-child(7)").inner_text().strip().replace("\n", " ")
        }

    # -------------------------------------------------------------------------
    # 5. Detail View
    # -------------------------------------------------------------------------
    def open_product_detail(self, barcode: str):
        """Clicks the product row matching barcode to navigate into 360° detail page."""
        row = self.page.locator(f"table tbody tr:has-text('{barcode}')").first
        expect(row).to_be_visible(timeout=15000)
        row.click()
        self.page.wait_for_url(lambda u: "detail" in u, timeout=20000)
        self.page.wait_for_selector(".v-tab, button:has-text('MORE')", timeout=15000)
        self.wait_for_seconds(1)
        print(f"[ProductCRUDPage] Opened 360° detail view for: {barcode}")

    def get_detail_data(self) -> Dict[str, Any]:
        """Extracts summary metrics and basic info from product detail page."""
        return self.page.evaluate("""() => {
            const barcode = document.querySelector('.custom-barcode') ? document.querySelector('.custom-barcode').innerText.trim() : '';
            const tabs = Array.from(document.querySelectorAll('.v-tab')).map(t => t.innerText.trim().replace(/\\n/g, ' '));
            const bodyText = document.body.innerText;
            return {
                barcode,
                tabs,
                bodySnippet: bodyText.substring(0, 500)
            };
        }""")

    def switch_detail_tab(self, tab_name: str):
        """Switches active detail sub-tab (OVERVIEW, SUPPLIER, PRICING, ATTACHMENTS, INVENTORY, HISTORY)."""
        tab = self.page.locator(f".v-tab:has-text('{tab_name}')").first
        expect(tab).to_be_visible(timeout=10000)
        tab.click()
        self.wait_for_seconds(1.5)
        if "INVENTORY" in tab_name.upper():
            try:
                self.page.locator(".v-window-item--active tbody tr td:not([colspan])").first.wait_for(state="visible", timeout=8000)
            except Exception:
                self.wait_for_seconds(2.0)
        print(f"[ProductCRUDPage] Switched to tab: {tab_name}")

    # -------------------------------------------------------------------------
    # 6. Update Product
    # -------------------------------------------------------------------------
    def update_product(self, product_id: str, update_data: Dict[str, Any]):
        """
        Navigates to product edit page, modifies fields, and saves updates.
        """
        self.navigate_edit(product_id)

        new_name = update_data.get("name")
        new_desc = update_data.get("description")

        if new_name:
            name_el = self.page.locator("#product-name")
            name_el.click()
            self.page.keyboard.press("Control+A")
            self.page.keyboard.press("Backspace")
            name_el.press_sequentially(new_name, delay=20)
            name_el.press("Tab")
            self.wait_for_seconds(0.5)

        if new_desc:
            desc_el = self.page.locator("textarea[placeholder='Description']")
            if desc_el.is_visible():
                desc_el.click()
                self.page.keyboard.press("Control+A")
                self.page.keyboard.press("Backspace")
                desc_el.press_sequentially(new_desc, delay=15)
                desc_el.press("Tab")
                self.wait_for_seconds(0.3)

        update_btn = self.page.locator("button:has-text('UPDATE PRODUCT')")
        expect(update_btn).to_be_enabled(timeout=10000)
        update_btn.click()
        self.page.wait_for_url(lambda u: "update" not in u, timeout=25000)
        self.page.wait_for_load_state("networkidle")
        self.wait_for_seconds(2)
        print(f"[ProductCRUDPage] Updated product {product_id} with name: {new_name}")

    # -------------------------------------------------------------------------
    # 7. Status Lifecycle (Active / Inactive)
    # -------------------------------------------------------------------------
    def update_status(self, action: str):
        """
        Clicks MORE... menu and selects action ('MARK AS IN-ACTIVE' or 'MARK AS ACTIVE').
        Handles any confirmation dialogs if triggered.
        """
        more_btn = self.page.locator("button:has-text('MORE')").first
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

        print(f"[ProductCRUDPage] Executed status lifecycle action: {action}")
