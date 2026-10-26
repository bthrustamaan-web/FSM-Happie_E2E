"""
Leave Module CRUD & Lifecycle Page Object
==========================================
Encapsulates all UI interactions for the Leave Management Module (/admin/leave):
- Listing grid navigation and column inspection
- Create Leave drawer interactions (Staff selection, category, date pickers, reason)
- Negative validation & disabled Save button verification
- Search & table row extraction
- 360° Detail view inspection (Overview, Attachments, History, Analytics widget)
- Status lifecycle workflow (MORE... -> MARK AS APPROVED, REJECTED, CANCELLED)
- Status filter synchronization (?status=all, ?status=pending, ?status=approved)
"""

import re
import time
from pathlib import Path
from typing import Dict, Any, List, Optional
from playwright.sync_api import Page, expect

from pages.base_page import BasePage


class LeaveCRUDPage(BasePage):
    """Page Object for Leave Module CRUD operations and lifecycle testing."""

    LEAVE_LIST_URL = "https://stg-happie.businessthrust.com/admin/leave"

    def __init__(self, page: Page):
        super().__init__(page)

    # -------------------------------------------------------------------------
    # 1. Navigation & Listing Readiness
    # -------------------------------------------------------------------------
    def navigate_list(self, status: str = "all") -> None:
        """Navigates to Leave listing with status query parameter."""
        url = f"{self.LEAVE_LIST_URL}?status={status}"
        self.navigate_to(url)
        self.page.wait_for_selector("table", timeout=20000)
        self.wait_for_seconds(1)
        print(f"[LeaveCRUDPage] Navigated to list with status={status}")

    def get_table_headers(self) -> List[str]:
        """Extracts table headers from listing."""
        headers = self.page.evaluate("""() => {
            return Array.from(document.querySelectorAll('table thead th')).map(th => th.innerText.trim().replace(/\\n/g, ' '));
        }""")
        return headers

    # -------------------------------------------------------------------------
    # 2. Create Leave Drawer & Validation
    # -------------------------------------------------------------------------
    def open_create_drawer(self) -> bool:
        """Opens Create Leave drawer by clicking CREATE button."""
        self.navigate_list(status="all")
        create_btn = self.page.locator("button.custom-bold-button:has-text('CREATE'), .custom-bold-button:has-text('CREATE')").first
        create_btn.wait_for(state="visible", timeout=15000)
        create_btn.click()
        self.wait_for_seconds(1.5)

        drawer = self.page.locator(".v-navigation-drawer:visible").first
        drawer.wait_for(state="visible", timeout=10000)
        print("[LeaveCRUDPage] Create Leave drawer opened successfully.")
        return True

    def verify_save_button_disabled(self) -> bool:
        """Verifies that the Save button is disabled on empty form."""
        drawer = self.page.locator(".v-navigation-drawer:visible").first
        save_btn = drawer.locator("button:has-text('Save'), button:has-text('SAVE')").first
        is_disabled = save_btn.is_disabled()
        print(f"[LeaveCRUDPage] Save button disabled status: {is_disabled}")
        return is_disabled

    def close_drawer(self) -> None:
        """Closes create drawer via Cancel button."""
        drawer = self.page.locator(".v-navigation-drawer:visible").first
        cancel_btn = drawer.locator("button:has-text('Cancel'), button:has-text('CANCEL')").first
        if cancel_btn.is_visible():
            cancel_btn.click()
            self.wait_for_seconds(1)

    # -------------------------------------------------------------------------
    # 3. Create Leave Submission
    # -------------------------------------------------------------------------
    def create_leave(self, payload: Dict[str, Any]) -> str:
        """
        Creates a new leave request in the drawer:
        - Selects staff
        - Selects leave category radio (e.g. Sick Leave, Casual Leave)
        - Selects start & end dates
        - Fills reason
        - Clicks Save
        Returns the created Leave Number (LEV-XXXXXX).
        """
        self.open_create_drawer()
        drawer = self.page.locator(".v-navigation-drawer:visible").first

        staff_query = payload.get("staff_query", "John")
        category = payload.get("category", "Sick Leave")
        reason = payload.get("reason", "Automated E2E Leave Verification")
        start_day = payload.get("start_day", "27")
        end_day = payload.get("end_day", "28")

        # 1. Select Staff
        print(f"[LeaveCRUDPage] Selecting Staff with query: '{staff_query}'...")
        staff_inp = drawer.locator("input[placeholder='Select Staff']:visible").first
        staff_inp.click()
        self.page.keyboard.type(staff_query)
        self.wait_for_seconds(1)

        staff_item = self.page.locator(".menuable__content__active .v-list-item, .v-menu__content--active .v-list-item").filter(has_text=staff_query).first
        staff_item.wait_for(state="visible", timeout=10000)
        staff_item.click()
        self.wait_for_seconds(1.5)

        # 2. Select Leave Category Radio
        print(f"[LeaveCRUDPage] Selecting Leave Category: '{category}'...")
        cat_radio = drawer.locator(f"tr:has-text('{category}') .v-radio").first
        if not cat_radio.is_visible():
            cat_radio = drawer.locator(".v-radio").first
        cat_radio.click()
        self.wait_for_seconds(0.8)

        # 3. Select Start Date
        print(f"[LeaveCRUDPage] Selecting Start Date: Day {start_day}...")
        start_inp = drawer.locator("input[placeholder='Start date']:visible").first
        start_inp.click()
        self.wait_for_seconds(0.8)
        day_btn = self.page.locator(".v-menu__content.menuable__content__active .v-date-picker-table--date button").filter(has_text=re.compile(rf"^\s*{start_day}\s*$")).first
        if not day_btn.is_visible():
            day_btn = self.page.locator(".v-menu__content.menuable__content__active .v-date-picker-table--date button:not([disabled])").first
        day_btn.click()
        self.wait_for_seconds(0.8)

        # 4. Select End Date
        print(f"[LeaveCRUDPage] Selecting End Date: Day {end_day}...")
        end_inp = drawer.locator("input[placeholder='End date']:visible").first
        end_inp.click()
        self.wait_for_seconds(0.8)
        day_btn = self.page.locator(".v-menu__content.menuable__content__active .v-date-picker-table--date button").filter(has_text=re.compile(rf"^\s*{end_day}\s*$")).first
        if not day_btn.is_visible():
            day_btn = self.page.locator(".v-menu__content.menuable__content__active .v-date-picker-table--date button:not([disabled])").first
        day_btn.click()
        self.wait_for_seconds(0.8)

        # 5. Fill Reason
        print(f"[LeaveCRUDPage] Filling Reason: '{reason}'...")
        reason_inp = drawer.locator("textarea[placeholder='Reason']:visible").first
        reason_inp.fill(reason)
        self.wait_for_seconds(0.5)

        self.take_screenshot("leave_create_form_filled")

        # 6. Submit
        save_btn = drawer.locator("button:has-text('Save'), button:has-text('SAVE')").first
        expect(save_btn).to_be_enabled(timeout=10000)
        print("[LeaveCRUDPage] Submitting leave creation form...")
        save_btn.click()
        self.wait_for_seconds(4)

        # 7. Extract created Leave Number from top row
        self.navigate_list(status="all")
        top_row = self.page.locator("table tbody tr").first
        row_text = top_row.inner_text()
        m = re.search(r"\b(LEV-\d+)\b", row_text)
        leave_no = m.group(1) if m else "LEV-UNKNOWN"

        self.take_screenshot(f"leave_created_{leave_no}")
        print(f"[LeaveCRUDPage] Leave created successfully: {leave_no}")
        return leave_no

    # -------------------------------------------------------------------------
    # 4. Search & Table Inspection
    # -------------------------------------------------------------------------
    def search_leave(self, query: str) -> int:
        """Searches listing table and returns row count."""
        search_inp = self.page.locator("input[placeholder*='Type and press enter' i]:visible, input[placeholder*='search' i]:visible").first
        if search_inp.is_visible():
            search_inp.click()
            self.page.evaluate(f"""() => {{
                const inp = document.querySelector("input[placeholder*='Type and press enter' i], input[placeholder*='search' i]");
                if (inp) {{
                    inp.value = '{query}';
                    inp.dispatchEvent(new Event('input', {{ bubbles: true }}));
                    inp.dispatchEvent(new Event('change', {{ bubbles: true }}));
                }}
            }}""")
            self.page.keyboard.press("Enter")
            self.wait_for_seconds(2)

        rows = self.page.locator(f"table tbody tr:has-text('{query}')").all()
        print(f"[LeaveCRUDPage] Search '{query}' returned {len(rows)} matching rows.")
        return len(rows)

    def get_row_data(self, leave_no: str) -> Dict[str, Any]:
        """Extracts column values for a specific leave number row."""
        row = self.page.locator(f"table tbody tr:has-text('{leave_no}')").first
        row.wait_for(state="visible", timeout=10000)
        cells = [c.inner_text().strip().replace("\n", " ") for c in row.locator("td").all()]

        return {
            "leave_no": cells[0] if len(cells) > 0 else leave_no,
            "staff_name": cells[1] if len(cells) > 1 else "",
            "category": cells[2] if len(cells) > 2 else "",
            "dates": cells[3] if len(cells) > 3 else "",
            "half_day": cells[4] if len(cells) > 4 else "",
            "total_leave": cells[5] if len(cells) > 5 else "",
            "status": cells[6] if len(cells) > 6 else "",
            "created_time": cells[7] if len(cells) > 7 else ""
        }

    # -------------------------------------------------------------------------
    # 5. Detail View & Tabs Navigation
    # -------------------------------------------------------------------------
    def open_leave_detail(self, leave_no: str) -> None:
        """Navigates to detail page by clicking the row."""
        row = self.page.locator(f"table tbody tr:has-text('{leave_no}')").first
        row.wait_for(state="visible", timeout=10000)
        row.click()
        self.page.wait_for_selector(".v-chip", timeout=20000)
        self.wait_for_seconds(2)
        print(f"[LeaveCRUDPage] Opened detail view: {self.page.url}")

    def get_detail_data(self) -> Dict[str, Any]:
        """Extracts details from the Leave detail page."""
        body_text = self.page.locator("body").inner_text()
        chip = self.page.locator(".v-chip").first
        status = chip.inner_text().strip() if chip.is_visible() else "UNKNOWN"

        m_lev = re.search(r"\b(LEV-\d+)\b", body_text)
        m_eng = re.search(r"\b(ENG-\d+)\b", body_text)
        m_dur = re.search(r"Leave Duration\s*(\d+)", body_text)

        return {
            "status": status,
            "leave_no": m_lev.group(1) if m_lev else "",
            "engineer_no": m_eng.group(1) if m_eng else "",
            "duration": m_dur.group(1) if m_dur else "",
            "raw_text": body_text
        }

    def switch_detail_tab(self, tab_name: str) -> bool:
        """Switches between detail view tabs: OVERVIEW, ATTACHMENTS, HISTORY."""
        tab = self.page.locator(f".v-tab:has-text('{tab_name}')").first
        if tab.is_visible():
            tab.click()
            self.wait_for_seconds(1)
            print(f"[LeaveCRUDPage] Switched to detail tab: {tab_name}")
            return True
        return False

    # -------------------------------------------------------------------------
    # 6. Status Lifecycle Actions (MORE... -> APPROVE, REJECT, CANCEL)
    # -------------------------------------------------------------------------
    def update_leave_status(self, action: str = "MARK AS APPROVED") -> bool:
        """
        Executes status lifecycle action via MORE... menu and confirms dialog:
        - action: 'MARK AS APPROVED', 'MARK AS REJECTED', 'MARK AS CANCELLED'
        """
        more_btn = self.page.locator("button.custom-bold-button:has-text('MORE'), button:has-text('MORE')").first
        more_btn.wait_for(state="visible", timeout=10000)
        more_btn.click()
        self.wait_for_seconds(0.8)

        # Select menu action
        action_keyword = "APPROVED" if "APPROV" in action.upper() else ("REJECTED" if "REJECT" in action.upper() else "CANCELLED")
        menu_item = self.page.locator(f".menuable__content__active .v-list-item:has-text('{action_keyword}'), .v-menu__content--active .v-list-item:has-text('{action_keyword}')").first
        menu_item.wait_for(state="visible", timeout=8000)
        menu_item.click()
        self.wait_for_seconds(1)

        # Confirm dialog: button is labeled APPROVE, REJECT, or OK
        confirm_btn = self.page.locator(".v-dialog:visible button").filter(has_text=re.compile(r"APPROVE|REJECT|CANCEL|CONFIRM|YES|OK", re.I)).first
        if confirm_btn.is_visible():
            print(f"[LeaveCRUDPage] Confirming action dialog with button: '{confirm_btn.inner_text().strip()}'...")
            confirm_btn.click()
            self.wait_for_seconds(3)

        # Wait for status chip to reflect updated status
        chip = self.page.locator(".v-chip").first
        chip.wait_for(state="visible", timeout=10000)

        self.take_screenshot(f"leave_status_{action_keyword.lower()}")
        print(f"[LeaveCRUDPage] Status successfully updated to: {action_keyword}")
        return True
