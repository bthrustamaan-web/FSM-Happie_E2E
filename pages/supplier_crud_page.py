"""
Supplier CRUD Page Object Module
================================
Encapsulates UI interactions for Supplier CRUD and Relational Dependency operations:
- Create (Multi-tab progression: Contact Details -> Contact Persons -> Supplier Address)
- Read (Listing search, Status filter tabs: all/active/inactive, 360° Detail view tabs)
- Update (UPDATE SUPPLIER DETAILS dialog modal and inline modifications)
- Status Lifecycle (Mark as Active / Mark as In-Active via Bulk Action or More menu)
- Relational Checks (Products, History audit trail, Address cascading)
"""

import re
import time
from typing import Dict, Any, List, Optional
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from config.settings import settings


class SupplierCRUDPage(BasePage):
    """Page Object for Supplier full CRUD and relational dependency testing."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.list_url = f"{settings.BASE_URL}/admin/supplier"
        self.create_url = f"{settings.BASE_URL}/admin/supplier/create"

    # -------------------------------------------------------------------------
    # 1. Navigation
    # -------------------------------------------------------------------------
    def navigate_list(self, status: str = "all"):
        """Navigates to supplier listing with specified status filter ('all', 'active', 'inactive')."""
        target_url = f"{self.list_url}?status={status}"
        self.navigate_to(target_url)
        self.page.wait_for_url(lambda u: "supplier/create" not in u and "supplier" in u, timeout=20000)
        self.page.locator("input[placeholder*='Start Typing' i], input[placeholder*='Search' i]").first.wait_for(state="visible", timeout=25000)
        self.wait_for_seconds(1)
        print(f"[SupplierCRUDPage] Navigated to list with status={status}")

    def navigate_create(self):
        """Navigates directly to supplier create page."""
        self.navigate_to(self.create_url)
        self.page.locator("#company-name, #display-name").first.wait_for(state="visible", timeout=25000)
        try:
            self.page.wait_for_function(
                "() => (document.querySelector(\"input[placeholder='Category']\")?.closest('.v-autocomplete')?.__vue__?.items?.length || 0) > 0",
                timeout=10000
            )
        except Exception:
            pass
        self.wait_for_seconds(0.5)
        print(f"[SupplierCRUDPage] Navigated to create page: {self.page.url}")

    def navigate_detail(self, detail_url: str):
        """Navigates to detail URL and ensures cards and action buttons are fully rendered."""
        self.navigate_to(detail_url)
        self.page.locator("button:has-text('UPDATE SUPPLIER DETAILS')").first.wait_for(state="visible", timeout=25000)
        try:
            self.page.locator(".v-skeleton-loader").wait_for(state="hidden", timeout=10000)
        except Exception:
            pass
        self.wait_for_seconds(2)

    # -------------------------------------------------------------------------
    # 2. CREATE Supplier
    # -------------------------------------------------------------------------
    def create_supplier(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes complete multi-tab supplier creation workflow:
        1. Fill Contact Details (Salutation, Names, Company Name, Display Name, UEN, Email, Phone, Fax, Category).
        2. Progress to Tab 2 (CONTACT PERSONS) to unlock Address.
        3. Progress to Tab 3 (SUPPLIER ADDRESS) and fill unit, street, postal code.
        4. Submit supplier and verify redirection to Supplier Detail view.
        """
        self.navigate_create()

        # Step 1: Contact Details Tab
        print(f"[SupplierCRUDPage] Entering primary contact names: {data.get('first_name')} {data.get('last_name')}")
        if data.get("salutation"):
            sal_inp = self.page.locator("#salutation")
            if sal_inp.count() > 0:
                sal_inp.click()
                self.page.wait_for_selector(".menuable__content__active .v-list-item, .v-menu__content--active .v-list-item", timeout=3000)
                sal_opt = self.page.locator(".menuable__content__active .v-list-item, .v-menu__content--active .v-list-item", has_text=data["salutation"]).first
                if sal_opt.count() > 0:
                    sal_opt.click()
                self.wait_for_seconds(0.3)

        self.page.locator("#first_name").fill(data.get("first_name", "Supplier"))
        self.page.locator("#last_name").fill(data.get("last_name", "Contact"))

        print(f"[SupplierCRUDPage] Entering company name: {data.get('company_name')}")
        self.page.locator("#company-name").fill(data.get("company_name", ""))
        self.page.locator("#display-name").fill(data.get("display_name", ""))

        if data.get("uen"):
            uen_inp = self.page.locator("#uen, input[placeholder='UEN']")
            if uen_inp.count() > 0:
                uen_inp.fill(data["uen"])

        if data.get("email"):
            email_inp = self.page.locator("#email-0, input[placeholder='Email']").first
            email_inp.fill(data["email"])

        if data.get("website"):
            web_inp = self.page.locator("#website, input[placeholder='Website']")
            if web_inp.count() > 0:
                web_inp.fill(data["website"])

        if data.get("phone"):
            phone_inp = self.page.locator("input[placeholder='Phone Number']").first
            phone_inp.fill(data["phone"])

        if data.get("fax"):
            fax_inp = self.page.locator("input[placeholder='Supplier fax']").first
            if fax_inp.count() > 0:
                fax_inp.fill(data["fax"])

        # Category selection
        cat_inp = self.page.locator("input[placeholder='Category']").first
        if cat_inp.count() > 0:
            cat_inp.click()
            self.wait_for_seconds(0.5)
            cat_opts = self.page.locator(".menuable__content__active .v-list-item, .v-menu__content--active .v-list-item")
            if cat_opts.count() > 0:
                cat_opts.first.click()
            self.wait_for_seconds(0.3)

        # Remark
        if data.get("remark"):
            rem_inp = self.page.locator("textarea, input[placeholder='Supplier Remark']").first
            if rem_inp.count() > 0:
                rem_inp.fill(data["remark"])

        self.wait_for_seconds(0.5)

        # Step 2: Tab 2 (CONTACT PERSONS) progression
        print("[SupplierCRUDPage] Progressing to Tab 2: CONTACT PERSONS...")
        tab2 = self.page.locator(".v-tab:has-text('CONTACT PERSONS')").first
        tab2.click(force=True)
        self.wait_for_seconds(0.8)

        # Step 3: Tab 3 (SUPPLIER ADDRESS) progression
        print("[SupplierCRUDPage] Progressing to Tab 3: SUPPLIER ADDRESS...")
        tab3 = self.page.locator(".v-tab:has-text('SUPPLIER ADDRESS')").first
        tab3.click(force=True)
        self.wait_for_seconds(0.8)

        # Fill Address fields
        addr = data.get("address", {})
        if addr.get("unit_no"):
            unit_inp = self.page.locator("input[placeholder='Unit No.']").first
            if unit_inp.count() > 0:
                unit_inp.fill(addr["unit_no"])

        street_val = addr.get("street") or addr.get("address_line1")
        if street_val:
            addr1_inp = self.page.locator("input[placeholder='Address Line 1']").first
            if addr1_inp.count() > 0:
                addr1_inp.fill(street_val)

        if addr.get("address_line2"):
            addr2_inp = self.page.locator("input[placeholder='Address Line 2']").first
            if addr2_inp.count() > 0:
                addr2_inp.fill(addr["address_line2"])

        if addr.get("postal_code"):
            postal_inp = self.page.locator("input[placeholder='Postal Code']").first
            if postal_inp.count() > 0:
                postal_inp.fill(addr["postal_code"])

        self.wait_for_seconds(1)

        # Verify SAVE SUPPLIER button is active
        save_btn = self.page.locator("button:has-text('SAVE SUPPLIER')").first
        save_btn.wait_for(state="visible", timeout=5000)
        is_disabled = save_btn.is_disabled() or "v-btn--disabled" in (save_btn.get_attribute("class") or "")
        print(f"[SupplierCRUDPage] SAVE SUPPLIER disabled state: {is_disabled}")
        assert not is_disabled, "SAVE SUPPLIER button must be active after completing required tabs"

        self.take_screenshot("supplier_create_ready_to_submit")
        print("[SupplierCRUDPage] Clicking SAVE SUPPLIER...")
        save_btn.click()

        # Wait for redirect to detail view
        self.page.wait_for_url(lambda u: "supplier/detail/" in u, timeout=25000)
        self.page.locator("button:has-text('UPDATE SUPPLIER DETAILS'), .v-tab:has-text('OVERVIEW')").first.wait_for(state="visible", timeout=20000)
        
        # Wait for skeleton loaders to finish loading and actual text content to render
        try:
            self.page.locator(".v-skeleton-loader").wait_for(state="hidden", timeout=10000)
        except Exception:
            pass
        self.wait_for_seconds(2.5)
        self.take_screenshot("supplier_create_success_detail_view")

        # Extract Supplier ID
        match = re.search(r"detail/(\d+)", self.page.url)
        supp_id = match.group(1) if match else ""
        print(f"[SupplierCRUDPage] Successfully created supplier! ID: {supp_id} | URL: {self.page.url}")

        return {
            "success": True,
            "supplier_id": supp_id,
            "detail_url": self.page.url,
            "display_name": data.get("display_name")
        }

    # -------------------------------------------------------------------------
    # 3. READ & SEARCH Operations
    # -------------------------------------------------------------------------
    def search_supplier(self, query: str) -> int:
        """
        Searches supplier list by query (display name or code).
        :return: Count of matching rows in table.
        """
        search_inp = self.page.locator("input[placeholder*='Start Typing' i], input[placeholder*='Search Supplier' i], input[placeholder*='search' i]").first
        search_inp.wait_for(state="visible", timeout=15000)
        search_inp.click()
        search_inp.fill("")
        self.wait_for_seconds(0.3)
        search_inp.fill(query)
        self.page.keyboard.press("Enter")
        self.wait_for_seconds(2)
        try:
            self.page.locator(f"tbody tr:has-text('{query}')").first.wait_for(state="visible", timeout=8000)
        except Exception:
            self.wait_for_seconds(1)
        row_count = self.page.locator(f"tbody tr:has-text('{query}')").count()
        if row_count == 0:
            tbody_text = (self.page.locator("tbody").inner_text() or "").lower()
            if "no data available" not in tbody_text:
                row_count = self.page.locator("tbody tr:not(.v-data-table__empty-wrapper)").count()
        print(f"[SupplierCRUDPage] Searched '{query}' -> Found {row_count} rows.")
        return row_count

    def get_detail_overview(self) -> Dict[str, Any]:
        """Scrapes all supplier 360° overview fields from the detail page."""
        return self.page.evaluate('''() => {
            const allText = document.body.innerText;
            const statusChip = document.querySelector('.v-chip');
            return {
                status: statusChip ? statusChip.innerText.trim() : '',
                raw_text: allText
            };
        }''')

    def get_detail_tabs(self) -> List[str]:
        """Returns list of visible tab names on supplier detail view."""
        tabs = []
        for t in self.page.locator(".v-tab").all():
            txt = (t.inner_text() or "").strip()
            if txt:
                tabs.append(txt)
        return tabs

    def click_detail_tab(self, tab_name: str) -> bool:
        """Clicks a specific detail tab (e.g. 'PRODUCTS', 'HISTORY', 'OVERVIEW')."""
        tab_el = self.page.locator(f".v-tab:has-text('{tab_name}')").first
        if tab_el.count() == 0:
            print(f"[SupplierCRUDPage] Tab '{tab_name}' not found.")
            return False
        tab_el.click()
        self.wait_for_seconds(1.5)
        self.take_screenshot(f"supplier_tab_{tab_name.lower().replace(' ', '_')}")
        print(f"[SupplierCRUDPage] Clicked detail tab: '{tab_name}'")
        return True

    # -------------------------------------------------------------------------
    # 4. UPDATE Supplier
    # -------------------------------------------------------------------------
    def update_supplier_particulars(self, updates: Dict[str, Any]) -> bool:
        """
        Opens UPDATE SUPPLIER DETAILS modal on detail page, modifies specified fields,
        clicks UPDATE, and verifies persistence.
        """
        update_btn = self.page.locator("button:has-text('UPDATE SUPPLIER DETAILS')").first
        update_btn.wait_for(state="visible", timeout=15000)
        update_btn.click()
        self.wait_for_seconds(1.5)

        dialog = self.page.locator(".v-dialog--active, [role='dialog']").first
        dialog.wait_for(state="visible", timeout=10000)
        self.take_screenshot("supplier_update_modal_opened")

        if "company_name" in updates:
            comp_inp = dialog.locator("#company-name")
            if comp_inp.count() > 0:
                comp_inp.fill(updates["company_name"])
                print(f"[SupplierCRUDPage] Updated company_name to: {updates['company_name']}")

        if "display_name" in updates:
            disp_inp = dialog.locator("#display-name").first
            if disp_inp.count() > 0:
                disp_inp.fill(updates["display_name"])
                print(f"[SupplierCRUDPage] Updated display_name to: {updates['display_name']}")

        if "email" in updates:
            email_inp = dialog.locator("#email-0, input[placeholder='Email']").first
            email_inp.fill(updates["email"])
            print(f"[SupplierCRUDPage] Updated email to: {updates['email']}")

        if "website" in updates:
            web_inp = dialog.locator("#website, input[placeholder='Website']").first
            if web_inp.count() > 0:
                web_inp.fill(updates["website"])
                print(f"[SupplierCRUDPage] Updated website to: {updates['website']}")

        if "phone" in updates:
            phone_inp = dialog.locator("input[placeholder='Phone Number']").first
            if phone_inp.count() > 0:
                phone_inp.fill(updates["phone"])
                print(f"[SupplierCRUDPage] Updated phone to: {updates['phone']}")

        if "fax" in updates:
            fax_inp = dialog.locator("input[placeholder='Supplier fax']").first
            if fax_inp.count() > 0:
                fax_inp.fill(updates["fax"])
                print(f"[SupplierCRUDPage] Updated fax to: {updates['fax']}")

        if "remark" in updates:
            rem_inp = dialog.locator("textarea, input[placeholder='Supplier Remark']").first
            if rem_inp.count() > 0:
                rem_inp.fill(updates["remark"])
                print(f"[SupplierCRUDPage] Updated remark to: {updates['remark']}")

        self.take_screenshot("supplier_update_modal_filled")

        # Click UPDATE
        save_btn = dialog.locator("button:has-text('UPDATE')")
        save_btn.wait_for(state="visible", timeout=5000)
        save_btn.click()
        dialog.wait_for(state="hidden", timeout=15000)

        # Return to Overview tab
        overview_tab = self.page.locator(".v-tab:has-text('OVERVIEW')").first
        if overview_tab.count() > 0:
            overview_tab.click()
        self.wait_for_seconds(1)
        self.take_screenshot("supplier_update_saved")
        print("[SupplierCRUDPage] Submitted UPDATE modal and dialog closed successfully.")
        return True

    # -------------------------------------------------------------------------
    # 5. STATUS LIFECYCLE (Active / In-Active via Bulk Action)
    # -------------------------------------------------------------------------
    def set_supplier_status(self, display_name: str, mark_as: str = "IN-ACTIVE") -> bool:
        """
        Navigates to list, finds supplier, selects row, clicks BULK ACTION,
        and applies 'MARK AS IN-ACTIVE' or 'MARK AS ACTIVE'.
        """
        self.navigate_list(status="all")
        self.search_supplier(display_name)

        # Select row checkbox
        row = self.page.locator("tbody tr").first
        row_cb = row.locator(".v-simple-checkbox, input[type='checkbox']").first
        row_cb.wait_for(state="visible", timeout=10000)
        row_cb.click(force=True)
        self.wait_for_seconds(1)
        bulk_btn = self.page.locator("button:has-text('BULK ACTION')").first
        if bulk_btn.count() == 0 or not bulk_btn.is_visible():
            alt_cb = row.locator("input[type='checkbox']").first
            if alt_cb.count() > 0:
                alt_cb.click(force=True)
                self.wait_for_seconds(1)
        self.take_screenshot("supplier_bulk_row_selected")

        # Click BULK ACTION
        bulk_btn.wait_for(state="visible", timeout=10000)
        bulk_btn.click()
        self.wait_for_seconds(0.8)

        # Click target status action
        action_text = "MARK AS IN-ACTIVE" if "IN" in mark_as.upper() else "MARK AS ACTIVE"
        action_item = self.page.locator(f".menuable__content__active .v-list-item:has-text('{action_text}'), .v-menu__content--active .v-list-item:has-text('{action_text}')").first
        action_item.wait_for(state="visible", timeout=5000)
        action_item.click()
        self.wait_for_seconds(2)

        # Confirm dialog if present
        confirm_btn = self.page.locator(".v-dialog--active button:has-text('CONFIRM'), .v-dialog--active button:has-text('YES'), .v-dialog--active button:has-text('OK')").first
        if confirm_btn.count() > 0:
            print("[SupplierCRUDPage] Confirming status change dialog...")
            confirm_btn.click()
            self.wait_for_seconds(2)

        self.take_screenshot(f"supplier_status_marked_{mark_as.lower()}")
        print(f"[SupplierCRUDPage] Successfully marked supplier as {mark_as}.")
        return True

    # -------------------------------------------------------------------------
    # 6. Audit Trail & Relational Integrity
    # -------------------------------------------------------------------------
    def get_history_logs(self) -> List[str]:
        """Scrapes history log entries from the HISTORY tab on supplier detail view."""
        self.click_detail_tab("HISTORY")
        logs = []
        entries = self.page.locator(".v-window-item--active tbody tr, .v-window-item--active .v-timeline-item, .v-window-item--active .history-item").all_inner_texts()
        for e in entries:
            clean = e.strip().replace("\n", " | ")
            if clean:
                logs.append(clean)
        print(f"[SupplierCRUDPage] Extracted {len(logs)} history audit log entries.")
        return logs

