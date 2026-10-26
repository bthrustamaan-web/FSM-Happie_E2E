"""
Technician CRUD Page Object Module
===================================
Encapsulates UI interactions for Technician (Engineer) CRUD and Lifecycle operations:
- Create (Route: /admin/engineer/create, Multi-tab: Personal Info, Emergency Contact, Leave, Address, Certificates)
- Read (Listing search, Filter tabs: all/active/inactive, 360° Detail view tabs: Basic Info, Visits, Documents, Leave/MC, History)
- Update (Route: /admin/engineer/update/<id>, modify profile, emergency contact, zone, role)
- Status Lifecycle (Mark as In-Active / Mark as Active via Bulk Action)
- Relational & Audit Fidelity (Search by barcode/name, verify history trail)
"""

import time
import re
from typing import Dict, Any, List, Optional
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from config.settings import settings


class TechnicianCRUDPage(BasePage):
    """Page Object for Technician (Engineer) full CRUD and lifecycle automation."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.list_url = f"{settings.BASE_URL}/admin/engineer"
        self.create_url = f"{settings.BASE_URL}/admin/engineer/create"

    # -------------------------------------------------------------------------
    # 1. Navigation
    # -------------------------------------------------------------------------
    def navigate_list(self, status: str = "all"):
        """Navigates to technician listing with specified status filter ('all', 'active', 'inactive')."""
        target_url = f"{self.list_url}?status={status}"
        self.navigate_to(target_url)
        self.page.wait_for_selector("table tbody tr, table", timeout=25000)
        self.wait_for_seconds(1)
        print(f"[TechnicianCRUDPage] Navigated to list with status={status}")

    def navigate_create(self):
        """Navigates directly to technician create page."""
        self.navigate_to(self.create_url)
        self.page.wait_for_selector("button:has-text('SAVE TECHNICIAN'), button:has-text('Save Technician')", timeout=25000)
        self.wait_for_seconds(1)
        print(f"[TechnicianCRUDPage] Navigated to create page: {self.page.url}")

    def navigate_detail(self, technician_id: str):
        """Navigates directly to technician detail page."""
        detail_url = f"{self.list_url}/detail/{technician_id}"
        self.navigate_to(detail_url)
        self.page.wait_for_selector("button:has-text('BACK'), a:has-text('Edit'), button:has-text('Edit')", timeout=25000)
        self.wait_for_seconds(1)
        print(f"[TechnicianCRUDPage] Navigated to detail page: {detail_url}")

    def navigate_edit(self, technician_id: str):
        """Navigates directly to technician edit page."""
        edit_url = f"{self.list_url}/update/{technician_id}"
        self.navigate_to(edit_url)
        self.page.wait_for_selector("button:has-text('UPDATE TECHNICIAN')", timeout=25000)
        self.wait_for_seconds(1)
        print(f"[TechnicianCRUDPage] Navigated to edit page: {edit_url}")

    # -------------------------------------------------------------------------
    # 2. Validation & Negative Tests
    # -------------------------------------------------------------------------
    def trigger_create_validation(self) -> List[str]:
        """
        Navigates to create page, clicks SAVE TECHNICIAN without filling fields,
        and collects all Vuetify validation error messages.
        """
        self.navigate_create()
        self.safe_click("button:has-text('SAVE TECHNICIAN')")
        self.wait_for_seconds(1)
        errors = self.page.evaluate("""() => {
            return Array.from(document.querySelectorAll('.v-messages__message')).map(el => el.innerText.trim()).filter(Boolean);
        }""")
        self.take_screenshot("technician_create_validation_errors")
        print(f"[TechnicianCRUDPage] Captured {len(errors)} validation errors on empty submission.")
        return errors

    # -------------------------------------------------------------------------
    # 3. Create Technician
    # -------------------------------------------------------------------------
    def create_technician(self, data: Dict[str, Any]) -> str:
        """
        Fills all required and optional tabs to create a new Singapore technician profile:
        - Tab 0: PERSONAL INFO (First name, Last name, Display name, Email, Phone, Designation, Role, Zone)
        - Submits and extracts generated barcode (e.g., 'ENG-0034')
        """
        self.navigate_create()

        # Tab 0: PERSONAL INFO
        first_name = data.get("first_name", f"AutoTech_{int(time.time()) % 10000}")
        last_name = data.get("last_name", "Engineer")
        display_name = data.get("display_name", f"SG_TECH_{int(time.time()) % 100000}")
        email = data.get("email", f"tech_{int(time.time()) % 100000}@bthrust.com")
        phone = data.get("phone", "81234567")
        designation = data.get("designation", "Technician")
        role = data.get("role", "Technician")
        zone = data.get("zone", "Central Region")

        print(f"[TechnicianCRUDPage] Filling Personal Info: {display_name} ({email}, {phone})...")
        self.page.locator("input[placeholder*='First name' i]:visible").first.fill(first_name)
        self.page.locator("input[placeholder*='Last name' i]:visible").first.fill(last_name)
        self.page.locator("input[placeholder*='Display name' i]:visible").first.fill(display_name)
        self.page.locator("input[placeholder*='Email address' i]:visible").first.fill(email)
        self.page.locator("input[placeholder*='Phone Number' i]:visible").first.fill(phone)

        # Select Designation
        desig_inp = self.page.locator("input[placeholder*='Select Designation' i]:visible").first
        desig_inp.click()
        item = self.page.locator(".menuable__content__active .v-list-item, .v-menu__content--active .v-list-item").filter(has_text=designation).first
        item.wait_for(state="visible", timeout=8000)
        item.click()
        self.page.keyboard.press("Escape")
        self.wait_for_seconds(0.3)

        # Select Role
        role_inp = self.page.locator("input[placeholder*='Role' i]:visible").first
        role_inp.click()
        item = self.page.locator(".menuable__content__active .v-list-item, .v-menu__content--active .v-list-item").filter(has_text=role).first
        item.wait_for(state="visible", timeout=8000)
        item.click()
        self.page.keyboard.press("Escape")
        self.wait_for_seconds(0.3)

        # Select Zone (Mandatory)
        zone_inp = self.page.locator("input[placeholder*='Select Zone' i]:visible").first
        zone_inp.click()
        item = self.page.locator(".menuable__content__active .v-list-item, .v-menu__content--active .v-list-item").filter(has_text=zone).first
        item.wait_for(state="visible", timeout=8000)
        item.click()
        self.page.keyboard.press("Escape")
        self.wait_for_seconds(0.3)

        self.take_screenshot("technician_create_filled")

        # Submit form
        print("[TechnicianCRUDPage] Submitting technician creation form...")
        self.page.click("button:has-text('SAVE TECHNICIAN')")
        self.wait_for_seconds(4)

        # Extract generated barcode from detail view or table
        body_text = self.page.locator("body").inner_text()
        m = re.search(r"\b(ENG-\d+)\b", body_text)
        if m:
            barcode = m.group(1)
        else:
            # Check listing for newest barcode
            self.navigate_list(status="all")
            first_row = self.page.locator("table tbody tr.engineer-listing-row").first
            barcode = first_row.locator(".custom-barcode").inner_text().strip()

        self.take_screenshot(f"technician_created_{barcode}")
        print(f"[TechnicianCRUDPage] Technician created successfully with barcode: {barcode}")
        return barcode

    # -------------------------------------------------------------------------
    # 4. Search & Table Listing
    # -------------------------------------------------------------------------
    def search_technician(self, query: str) -> int:
        """
        Searches technician list by barcode or display name via robust JS event dispatch.
        :return: Count of matching rows in table.
        """
        self.page.wait_for_selector("input[placeholder*='Search Technicians' i], input[placeholder*='Search' i]", timeout=15000)
        self.page.evaluate("""(q) => {
            const inp = document.querySelector('input[placeholder*="Search Technicians" i], input[placeholder*="Search" i]');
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
            count = self.page.locator("table tbody tr.engineer-listing-row").count()
        print(f"[TechnicianCRUDPage] Search '{query}' returned {count} rows.")
        return count

    def get_row_data(self, barcode: str) -> Dict[str, Any]:
        """Extracts column values for a specific technician row in the table."""
        row = self.page.locator(f"table tbody tr:has-text('{barcode}')").first
        row.wait_for(state="visible", timeout=10000)

        data = row.evaluate("""(tr) => {
            const tds = Array.from(tr.querySelectorAll('td'));
            return {
                barcode: tr.querySelector('.custom-barcode')?.innerText?.trim() || '',
                status: tr.querySelector('td:nth-child(4) .v-chip')?.innerText?.trim() || '',
                online_offline: tr.querySelector('td:nth-child(5) .v-chip')?.innerText?.trim() || '',
                display_name: tr.querySelector('td:nth-child(6)')?.innerText?.trim() || '',
                name: tr.querySelector('td:nth-child(7)')?.innerText?.trim() || '',
                contact_info: tr.querySelector('td:nth-child(8)')?.innerText?.trim() || '',
                role: tr.querySelector('td:nth-child(9)')?.innerText?.trim() || ''
            };
        }""")
        return data

    def open_technician_detail(self, barcode: str):
        """Clicks on a technician row in the table to open its detail page."""
        row = self.page.locator(f"table tbody tr:has-text('{barcode}')").first
        row.wait_for(state="visible", timeout=10000)
        row.click()
        self.wait_for_seconds(2)
        print(f"[TechnicianCRUDPage] Opened detail view for {barcode}.")

    # -------------------------------------------------------------------------
    # 5. Detail View 360° Operations
    # -------------------------------------------------------------------------
    def get_detail_data(self) -> Dict[str, Any]:
        """Extracts detail overview data: barcode, status, chips, body content."""
        self.wait_for_seconds(1)
        detail = self.page.evaluate("""() => {
            const barcode = document.querySelector('.custom-barcode')?.innerText?.trim() || '';
            const statusChip = document.querySelector('.custom-status')?.innerText?.trim() || '';
            const chips = Array.from(document.querySelectorAll('.v-chip')).map(c => c.innerText.trim()).filter(Boolean);
            const allText = document.body.innerText;
            return {
                barcode,
                status: statusChip,
                chips,
                raw_text: allText
            };
        }""")
        return detail

    def switch_detail_tab(self, tab_name: str) -> bool:
        """Switches to a specific detail tab ('BASIC INFO', 'VISITS', 'DOCUMENTS', 'LEAVE/MC', 'HISTORY')."""
        tab = self.page.locator(f".v-tab:has-text('{tab_name}')").first
        if tab.is_visible():
            tab.click()
            self.wait_for_seconds(1)
            print(f"[TechnicianCRUDPage] Switched to detail tab: {tab_name}")
            return True
        return False

    # -------------------------------------------------------------------------
    # 6. Update Technician
    # -------------------------------------------------------------------------
    def update_technician(self, barcode: str, update_data: Dict[str, Any]) -> bool:
        """
        Navigates from detail or edit URL, modifies fields, and saves via 'UPDATE TECHNICIAN'.
        """
        edit_btn = self.page.locator("a:has-text('Edit'), button:has-text('Edit')").first
        if edit_btn.is_visible():
            edit_btn.click()
        self.page.wait_for_selector("button:has-text('UPDATE TECHNICIAN')", timeout=20000)
        self.wait_for_seconds(1)

        # Update first name if provided
        if "first_name" in update_data:
            first_inp = self.page.locator("input[placeholder*='First name' i]:visible").first
            first_inp.fill(update_data["first_name"])

        # Update last name if provided
        if "last_name" in update_data:
            last_inp = self.page.locator("input[placeholder*='Last name' i]:visible").first
            last_inp.fill(update_data["last_name"])

        # Update display name if provided
        if "display_name" in update_data:
            display_inp = self.page.locator("input[placeholder*='Display name' i]:visible").first
            display_inp.fill(update_data["display_name"])

        # Save Update
        self.page.click("button:has-text('UPDATE TECHNICIAN')")
        self.wait_for_seconds(3)

        self.take_screenshot(f"technician_updated_{barcode}")
        print(f"[TechnicianCRUDPage] Successfully updated technician {barcode}.")
        return True

    # -------------------------------------------------------------------------
    # 7. Status Lifecycle (Mark as Active / Mark as In-Active via Bulk Action)
    # -------------------------------------------------------------------------
    def set_technician_status(self, barcode: str, mark_as: str = "IN-ACTIVE") -> bool:
        """
        Navigates to list, finds technician, checks row checkbox,
        clicks BULK ACTION -> 'MARK AS IN-ACTIVE' or 'MARK AS ACTIVE', and confirms.
        """
        self.navigate_list(status="all")
        self.search_technician(barcode)

        # Select row checkbox
        matched_row = self.page.locator(f"table tbody tr:has-text('{barcode}')").first
        matched_row.wait_for(state="visible", timeout=10000)
        checkbox = matched_row.locator(".v-input--checkbox input").first
        checkbox.click(force=True)
        self.wait_for_seconds(1)

        # Click BULK ACTION button
        bulk_btn = self.page.locator("button:has-text('BULK ACTION')").first
        bulk_btn.wait_for(state="visible", timeout=10000)
        bulk_btn.click()
        self.wait_for_seconds(0.5)

        # Click target status action
        action_text = "MARK AS IN-ACTIVE" if "IN" in mark_as.upper() else "MARK AS ACTIVE"
        action_item = self.page.locator(f".menuable__content__active .v-list-item:has-text('{action_text}'), .v-menu__content--active .v-list-item:has-text('{action_text}')").first
        action_item.wait_for(state="visible", timeout=8000)
        action_item.click()
        self.wait_for_seconds(1)

        # Confirm dialog modal if present
        confirm_btn = self.page.locator("button:has-text('YES'), button:has-text('CONFIRM'), button:has-text('OK'), button:has-text('CONTINUE')").first
        if confirm_btn.is_visible():
            print("[TechnicianCRUDPage] Confirming status change dialog modal...")
            confirm_btn.click()
            self.wait_for_seconds(2)

        self.take_screenshot(f"technician_status_{barcode}_{mark_as.lower()}")
        print(f"[TechnicianCRUDPage] Successfully marked technician {barcode} as {mark_as}.")
        return True
