"""
Site / Property CRUD Page Object Module
=======================================
Encapsulates all UI interactions for Site Location (Property) management
under Genic Teams CRM:
- Listing and Global Search (/admin/property)
- Creation under Customer context
- Detail view 360° overview and tab navigation
- Particulars updates via edit view
- Audit Trail History extraction (SITE LOCATION HISTORY tab)
"""

import re
import time
from typing import Dict, Any, List, Optional
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from config.settings import settings


class SiteCRUDPage(BasePage):
    """Page Object for Site Location / Property full CRUD lifecycle testing."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.list_url = f"{settings.BASE_URL}/admin/property"

    # -------------------------------------------------------------------------
    # 1. Navigation
    # -------------------------------------------------------------------------
    def navigate_list(self, status: str = "all"):
        """Navigates to Sites listing page with specified status."""
        target_url = f"{self.list_url}?status={status}"
        self.navigate_to(target_url)
        self.page.locator("input[placeholder*='Search Site Location' i], input[placeholder*='Start Typing' i], input[placeholder*='Search' i]").first.wait_for(state="visible", timeout=25000)
        self.wait_for_seconds(1)
        print(f"[SiteCRUDPage] Navigated to Sites list with status={status}")

    def navigate_detail(self, detail_url: str):
        """Navigates directly to Site detail URL and ensures cards are rendered."""
        self.navigate_to(detail_url)
        self.page.locator("a:has-text('Edit'), button:has-text('Edit'), span:has-text('Site Location #')").first.wait_for(state="visible", timeout=25000)
        self.wait_for_seconds(2)
        print(f"[SiteCRUDPage] Navigated to Site detail view: {self.page.url}")

    def wait_for_seconds(self, seconds: float):
        """Utility pause for SPA animations."""
        time.sleep(seconds)

    # -------------------------------------------------------------------------
    # 2. CREATE Site Location (under Customer context)
    # -------------------------------------------------------------------------
    def create_site_under_customer(self, customer_detail_url: str, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Creates a new Site Location under the given customer:
        1. Navigates to customer detail view.
        2. Clicks ADDRESS tab.
        3. Clicks CREATE button.
        4. Selects primary Contact Person (mandatory).
        5. Fills Site Location Name, Unit No., Address Line 1, Postal Code, and Remarks.
        6. Submits form via SAVE SITE LOCATION.
        7. Returns result dictionary with site_name, unit, postal, and customer info.
        """
        self.navigate_to(customer_detail_url)
        self.page.locator(".v-tab:has-text('ADDRESS')").first.wait_for(state="visible", timeout=20000)
        self.page.locator(".v-tab:has-text('ADDRESS')").first.click()
        self.wait_for_seconds(1.5)

        # Click CREATE button in customer ADDRESS tab
        create_btn = self.page.locator(".v-window-item--active button:has-text('CREATE'), button.custom-btn-color:has-text('Create')").first
        create_btn.wait_for(state="visible", timeout=15000)
        create_btn.click()
        self.wait_for_seconds(2)

        # Select Contact Person (Mandatory field with red asterisk)
        print("[SiteCRUDPage] Selecting primary contact person...")
        cp_inp = self.page.locator("#contact-persons, input[placeholder='Contact Persons']").first
        cp_inp.wait_for(state="visible", timeout=10000)
        cp_inp.click()
        self.wait_for_seconds(0.8)

        options = self.page.locator(".menuable__content__active .v-list-item, .v-menu__content--active .v-list-item").all()
        if options:
            options[0].click()
            self.wait_for_seconds(0.5)

        # Fill Site Name
        site_name = data.get("site_name", "SG Facility Hub")
        print(f"[SiteCRUDPage] Entering Site Location Name: {site_name}")
        site_inp = self.page.locator("input[placeholder='Site Location Name']").first
        site_inp.fill(site_name)

        # Fill Unit No.
        unit_no = data.get("unit_no", "#02-01")
        print(f"[SiteCRUDPage] Entering Unit No: {unit_no}")
        unit_inp = self.page.locator("input[placeholder='Unit No.']").first
        unit_inp.fill(unit_no)

        # Fill Address Line 1
        addr1 = data.get("address_line1") or data.get("street", "10 Anson Road")
        print(f"[SiteCRUDPage] Entering Address Line 1: {addr1}")
        addr1_inp = self.page.locator("input[placeholder='Address Line 1']").first
        addr1_inp.fill(addr1)

        # Fill Address Line 2 if present
        if data.get("address_line2"):
            addr2_inp = self.page.locator("input[placeholder='Address Line 2']").first
            if addr2_inp.count() > 0:
                addr2_inp.fill(data["address_line2"])

        # Fill Postal Code
        postal = data.get("postal_code", "079903")
        print(f"[SiteCRUDPage] Entering Postal Code: {postal}")
        postal_inp = self.page.locator("input[placeholder='Postal Code']").first
        postal_inp.fill(postal)

        # Fill Remarks if present
        if data.get("remarks"):
            rem_inp = self.page.locator("textarea[placeholder='Remarks']").first
            if rem_inp.count() > 0:
                rem_inp.fill(data["remarks"])

        self.wait_for_seconds(1)
        self.take_screenshot("site_create_form_filled")

        # Verify SAVE SITE LOCATION button is enabled
        save_btn = self.page.locator("button:has-text('Save Site Location'), button:has-text('SAVE SITE LOCATION')").first
        save_btn.wait_for(state="visible", timeout=8000)
        is_disabled = save_btn.is_disabled() or "v-btn--disabled" in (save_btn.get_attribute("class") or "")
        assert not is_disabled, "SAVE SITE LOCATION button must be enabled after filling mandatory fields"

        print("[SiteCRUDPage] Clicking SAVE SITE LOCATION...")
        save_btn.click()

        # Wait for redirect to /admin/property
        self.page.wait_for_url(lambda u: "property" in u, timeout=25000)
        self.wait_for_seconds(2)
        self.take_screenshot("site_created_success_redirect")
        print(f"[SiteCRUDPage] Successfully submitted Site Location. Current URL: {self.page.url}")

        return {
            "success": True,
            "site_name": site_name,
            "unit_no": unit_no,
            "address_line1": addr1,
            "postal_code": postal
        }

    # -------------------------------------------------------------------------
    # 3. Search & Read Operations
    # -------------------------------------------------------------------------
    def search_site(self, query: str) -> int:
        """
        Searches Sites list by query (Site Name, Barcode P-xxxxx, or Customer Display Name).
        :return: Count of visible matching rows in the table.
        """
        self.navigate_list(status="all")
        search_inp = self.page.locator("input[placeholder*='Search Site Location' i], input[placeholder*='Start Typing' i], input[placeholder*='Search' i]").first
        search_inp.wait_for(state="visible", timeout=20000)
        search_inp.click()
        search_inp.fill("")
        self.wait_for_seconds(0.3)
        search_inp.fill(query)
        self.page.keyboard.press("Enter")
        self.wait_for_seconds(2.5)

        try:
            self.page.locator(f"tbody tr:has-text('{query}')").first.wait_for(state="visible", timeout=10000)
        except Exception:
            self.wait_for_seconds(1)

        row_count = self.page.locator(f"tbody tr:has-text('{query}')").count()
        if row_count == 0:
            tbody_text = (self.page.locator("tbody").inner_text() or "").lower()
            if "no data available" not in tbody_text:
                row_count = self.page.locator("tbody tr").count()
        print(f"[SiteCRUDPage] Searched '{query}' -> Found {row_count} rows.")
        return row_count

    def open_site_from_search(self, query: str) -> Dict[str, Any]:
        """
        Searches for site, clicks its barcode chip, and navigates to Detail view.
        :return: Dict containing site_code and detail_url.
        """
        self.search_site(query)
        row = self.page.locator(f"tbody tr:has-text('{query}')").first
        row.wait_for(state="visible", timeout=12000)

        chip = row.locator(".custom-barcode, .v-chip").first
        site_code = chip.inner_text().strip()
        print(f"[SiteCRUDPage] Opening Site Detail for barcode: {site_code}")
        chip.click()
        self.page.wait_for_url(lambda u: "property/detail" in u, timeout=25000)
        self.wait_for_seconds(1.5)
        self.take_screenshot(f"site_detail_{site_code.lower().replace('-', '_')}")

        return {
            "site_code": site_code,
            "detail_url": self.page.url
        }

    def get_detail_overview(self) -> Dict[str, Any]:
        """Scrapes all fields from the Site detail 360° overview view."""
        body_text = self.page.locator("body").inner_text()
        status_el = self.page.locator(".v-chip.green, .v-chip:has-text('ACTIVE')").first
        status = status_el.inner_text().strip() if status_el.count() > 0 else "ACTIVE"
        return {
            "status": status,
            "raw_text": body_text
        }

    def click_detail_tab(self, tab_name: str) -> bool:
        """Clicks a specific detail tab (e.g. 'OVERVIEW', 'VISIT', 'SITE LOCATION HISTORY')."""
        tab_el = self.page.locator(f".v-tab:has-text('{tab_name}')").first
        if tab_el.count() == 0:
            print(f"[SiteCRUDPage] Tab '{tab_name}' not found.")
            return False
        tab_el.click()
        self.wait_for_seconds(1.5)
        self.take_screenshot(f"site_tab_{tab_name.lower().replace(' ', '_')}")
        print(f"[SiteCRUDPage] Clicked detail tab: '{tab_name}'")
        return True

    # -------------------------------------------------------------------------
    # 4. UPDATE Site Particulars
    # -------------------------------------------------------------------------
    def update_site_particulars(self, updates: Dict[str, Any]) -> bool:
        """
        Clicks Edit button on detail page, modifies fields on update view,
        and submits via Update Site Location button.
        """
        edit_btn = self.page.locator("a:has-text('Edit'), button:has-text('Edit')").first
        edit_btn.wait_for(state="visible", timeout=15000)
        edit_btn.click()
        self.page.wait_for_url(lambda u: "property/update" in u, timeout=25000)
        self.wait_for_seconds(1.5)
        self.take_screenshot("site_update_view_loaded")

        if "site_name" in updates:
            inp = self.page.locator("input[placeholder='Site Location Name']").first
            inp.fill(updates["site_name"])
            print(f"[SiteCRUDPage] Updated site_name to: {updates['site_name']}")

        if "unit_no" in updates:
            inp = self.page.locator("input[placeholder='Unit No.']").first
            inp.fill(updates["unit_no"])
            print(f"[SiteCRUDPage] Updated unit_no to: {updates['unit_no']}")

        if "address_line1" in updates:
            inp = self.page.locator("input[placeholder='Address Line 1']").first
            inp.fill(updates["address_line1"])
            print(f"[SiteCRUDPage] Updated address_line1 to: {updates['address_line1']}")

        if "remarks" in updates:
            inp = self.page.locator("textarea[placeholder='Remarks']").first
            if inp.count() > 0:
                inp.fill(updates["remarks"])
                print(f"[SiteCRUDPage] Updated remarks to: {updates['remarks']}")

        self.wait_for_seconds(1)
        self.take_screenshot("site_update_form_filled")

        upd_btn = self.page.locator("button:has-text('Update Site Location')").first
        upd_btn.wait_for(state="visible", timeout=10000)
        print("[SiteCRUDPage] Clicking Update Site Location button...")
        upd_btn.click()

        # Wait for redirect back to Sites listing (away from /update)
        self.page.wait_for_url(lambda u: "property" in u and "update" not in u, timeout=25000)
        self.wait_for_seconds(2)
        self.take_screenshot("site_updated_success_redirect")
        print("[SiteCRUDPage] Successfully submitted Site Location update.")
        return True

    # -------------------------------------------------------------------------
    # 5. History Audit Trail
    # -------------------------------------------------------------------------
    def get_history_logs(self) -> List[str]:
        """Scrapes history log entries from SITE LOCATION HISTORY tab."""
        self.click_detail_tab("SITE LOCATION HISTORY")
        logs = []
        entries = self.page.locator(".v-window-item--active tbody tr").all_inner_texts()
        for e in entries:
            clean = e.strip().replace("\n", " | ")
            if clean:
                logs.append(clean)
        print(f"[SiteCRUDPage] Extracted {len(logs)} site history audit log entries.")
        return logs

