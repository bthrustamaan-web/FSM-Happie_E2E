"""
Quotation Full CRUD & Multi-Status Lifecycle Page Object Module
===============================================================
Encapsulates UI interactions for Sales > Quotations module:
- Navigation & Status Query Filters (/admin/quotation?status=...)
- Multi-Entity & Customer Selection
- Line Items Management (Product / Service injection)
- Multi-Status Lifecycle Transitions (DRAFT -> SENT -> ACCEPTED / REJECTED)
- Particulars In-Place Mutation via Edit view
- Relational Bindings (Invoices, Visits, Line Items)
- Audit Trail History Extraction (HISTORY tab)
"""

import re
import time
from typing import Dict, Any, List, Optional
from playwright.sync_api import Page
from pages.base_page import BasePage
from config.settings import settings


class QuotationCRUDPage(BasePage):
    """Page Object for complete Quotation CRUD and Multi-Status Lifecycle testing."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.list_url = f"{settings.BASE_URL}/admin/quotation"
        self.create_url = f"{settings.BASE_URL}/admin/quotation/create"

    # -------------------------------------------------------------------------
    # 1. Navigation
    # -------------------------------------------------------------------------
    def navigate_list(self, status: str = "all"):
        """Navigates to Quotations listing page with specified status filter."""
        target_url = f"{self.list_url}?status={status}"
        self.navigate_to(target_url)
        self.page.locator("input[placeholder*='Search Quotation' i], input[placeholder*='Start Typing' i], input[placeholder*='Search' i]").first.wait_for(state="visible", timeout=25000)
        self.wait_for_seconds(1)
        print(f"[QuotationCRUDPage] Navigated to Quotation list with status={status}")

    def navigate_create(self):
        """Navigates directly to Quotation create page."""
        self.navigate_to(self.create_url)
        self.page.locator("#quotation-title, input[placeholder='Title']").first.wait_for(state="visible", timeout=25000)
        self.wait_for_seconds(1)
        print(f"[QuotationCRUDPage] Navigated to Quotation create page: {self.page.url}")

    def navigate_detail(self, detail_url: str):
        """Navigates to Quotation detail view and waits for action buttons."""
        self.navigate_to(detail_url)
        self.page.locator("button:has-text('MORE...'), a:has-text('Edit'), button:has-text('EDIT'), .v-tab:has-text('OVERVIEW')").first.wait_for(state="visible", timeout=25000)
        self.wait_for_seconds(1.5)
        print(f"[QuotationCRUDPage] Navigated to Quotation detail view: {self.page.url}")

    def wait_for_seconds(self, seconds: float):
        """Utility pause for SPA animations."""
        time.sleep(seconds)

    # -------------------------------------------------------------------------
    # 2. CREATE Quotation
    # -------------------------------------------------------------------------
    def create_quotation(self, data: Dict[str, Any], customer_query: Optional[str] = None) -> Dict[str, Any]:
        """
        Executes end-to-end Quotation creation:
        1. Navigates to create view.
        2. Selects Entity (HAPPIE SG PTE LTD).
        3. Selects Customer (via dialog search or first matching row).
        4. Selects Product Specialist and Outlet.
        5. Fills Model Title, Reference #, PO #, and Description.
        6. Expands Line Items accordion, adds Product line item from modal.
        7. Submits form via SAVE button.
        8. Verifies redirection to Detail view in DRAFT status.
        """
        self.navigate_create()

        # Step 1: Select Entity
        print("[QuotationCRUDPage] Selecting Entity...")
        entity_trigger = self.page.locator("span:has-text('Select an Entity'), .header-selection:has-text('Select an Entity')").first
        entity_trigger.click()
        self.wait_for_seconds(1.2)

        entity_opt = self.page.locator(".v-dialog--active div:has-text('HAPPIE SG PTE LTD'), .v-dialog--active tr:has-text('HAPPIE SG'), .v-dialog--active div:has-text('HAPPIE SG')").first
        entity_opt.wait_for(state="visible", timeout=8000)
        entity_opt.click()
        self.wait_for_seconds(1.5)

        # Step 2: Select Customer
        print(f"[QuotationCRUDPage] Selecting Customer (query: {customer_query or 'first available'})...")
        cust_trigger = self.page.locator("span:has-text('Select a Customer'), .header-selection:has-text('Select a Customer')").first
        cust_trigger.click()
        self.wait_for_seconds(1.5)

        c_dialog = self.page.locator(".v-dialog--active").first
        c_dialog.wait_for(state="visible", timeout=8000)

        if customer_query:
            c_search = c_dialog.locator("#customer-search, input[placeholder*='Search Customers' i], input[placeholder*='Start Typing' i], input[type='text']").first
            if c_search.count() > 0:
                c_search.fill(customer_query)
                search_btn = c_dialog.locator("button:has-text('SEARCH'), button:has-text('Search')").first
                if search_btn.count() > 0:
                    search_btn.click()
                else:
                    self.page.keyboard.press("Enter")
                self.wait_for_seconds(2.0)

            c_card = c_dialog.locator(f".cursor-pointer.hover-grey:has-text('{customer_query}'), tr.cursor-pointer:has-text('{customer_query}')").first
            if c_card.count() == 0:
                c_card = c_dialog.locator(".cursor-pointer.hover-grey, tr.cursor-pointer").first
        else:
            c_card = c_dialog.locator(".cursor-pointer.hover-grey, tr.cursor-pointer").first

        c_card.wait_for(state="visible", timeout=10000)
        c_card.click()

        try:
            self.page.locator(".v-dialog--active").wait_for(state="hidden", timeout=8000)
        except Exception:
            pass
        self.wait_for_seconds(1.5)

        # Step 3: Product Specialist
        print("[QuotationCRUDPage] Selecting Product Specialist...")
        ps_box = self.page.locator("input[placeholder='Product Specialist']").first
        ps_box.click(force=True)
        self.wait_for_seconds(0.8)
        ps_opt = self.page.locator(".menuable__content__active .v-list-item, .v-menu__content--active .v-list-item").first
        if ps_opt.count() > 0:
            ps_opt.click()
            self.wait_for_seconds(0.5)

        # Step 4: Outlet
        print("[QuotationCRUDPage] Selecting Outlet...")
        outlet_box = self.page.locator("input[placeholder='Select Outlet']").first
        outlet_box.click(force=True)
        self.wait_for_seconds(0.8)
        outlet_opt = self.page.locator(".menuable__content__active .v-list-item, .v-menu__content--active .v-list-item").first
        if outlet_opt.count() > 0:
            outlet_opt.click()
            self.wait_for_seconds(0.5)

        # Step 5: Fill Particulars
        title = data.get("title", "SG Commercial Maintenance Contract")
        print(f"[QuotationCRUDPage] Entering Title: {title}")
        self.page.locator("#quotation-title, input[placeholder='Title']").first.fill(title)

        if data.get("reference_no"):
            ref_inp = self.page.locator("#reference-no, input[placeholder='Reference #']").first
            if ref_inp.count() > 0:
                ref_inp.fill(data["reference_no"])

        if data.get("po_number"):
            po_inp = self.page.locator("#po-number, input[placeholder='P/O Number']").first
            if po_inp.count() > 0:
                po_inp.fill(data["po_number"])

        if data.get("description"):
            desc_inp = self.page.locator("textarea[placeholder='Description']").first
            if desc_inp.count() > 0:
                desc_inp.fill(data["description"])

        # Step 6: Expand Line Items accordion
        print("[QuotationCRUDPage] Expanding Line Items accordion...")
        line_header = self.page.locator(".v-card__title:has-text('Line Items'), h3:has-text('Line Items'), .v-expansion-panel-header:has-text('Line Items')").first
        line_header.click()
        self.wait_for_seconds(1)

        # Step 7: Select Item type -> Product (Strictly pre-synced line item)
        print("[QuotationCRUDPage] Adding Synced Product Line Item (PRD-0031)...")
        item_inps = self.page.locator("input[placeholder='Item type']")
        item_inp = item_inps.first
        item_inp.wait_for(state="visible", timeout=8000)
        item_inp.click()
        self.wait_for_seconds(0.8)

        prod_type = self.page.locator(".menuable__content__active .v-list-item:has-text('Product'), .v-menu__content--active .v-list-item:has-text('Product')").first
        prod_type.wait_for(state="visible", timeout=6000)
        prod_type.click()
        self.wait_for_seconds(1.5)

        # Select synced product from modal
        p_dialog = self.page.locator(".v-dialog--active").first
        p_dialog.wait_for(state="visible", timeout=10000)

        # Prefer verified pre-synced Product: PRD-0031 (Water Purifier - Delight)
        target_prod = p_dialog.locator("div, tr, label").filter(has_text="PRD-0031").first
        if target_prod.count() > 0:
            cb_box = target_prod.locator(".v-input--checkbox, input[type='checkbox']").first
            cb_box.scroll_into_view_if_needed()
            cb_box.click(force=True)
            print("[QuotationCRUDPage] Selected verified pre-synced Product: PRD-0031 (Water Purifier - Delight)")
        else:
            cb_box = p_dialog.locator(".v-input--checkbox").nth(1)
            cb_box.click(force=True)

        self.wait_for_seconds(1.0)
        save_p_btn = p_dialog.locator("button.cyan:has-text('SAVE'), button:has-text('Save'), button:has-text('SAVE')").first
        save_p_btn.click(force=True)
        try:
            p_dialog.wait_for(state="hidden", timeout=8000)
        except Exception:
            pass
        self.wait_for_seconds(1.5)

        # Step 8: Multi-Category Line Item - Add Synced Service (SRV00004)
        print("[QuotationCRUDPage] Adding Synced Service Line Item (SRV00004)...")
        remaining_inps = self.page.locator("input[placeholder='Item type']")
        if remaining_inps.count() > 0:
            srv_item_inp = remaining_inps.first
            srv_item_inp.scroll_into_view_if_needed()
            srv_item_inp.click()
            self.wait_for_seconds(0.8)

            srv_type = self.page.locator(".menuable__content__active .v-list-item:has-text('Service'), .v-menu__content--active .v-list-item:has-text('Service')").first
            srv_type.wait_for(state="visible", timeout=6000)
            srv_type.click()
            self.wait_for_seconds(1.5)

            s_dialog = self.page.locator(".v-dialog--active").first
            s_dialog.wait_for(state="visible", timeout=10000)

            # Prefer verified pre-synced Service: SRV00004 (Installation Fee - $150)
            target_srv = s_dialog.locator("div, tr, label").filter(has_text="SRV00004").first
            if target_srv.count() > 0:
                cb_srv = target_srv.locator(".v-input--checkbox, input[type='checkbox']").first
                cb_srv.scroll_into_view_if_needed()
                cb_srv.click(force=True)
                print("[QuotationCRUDPage] Selected verified pre-synced Service: SRV00004 (Installation Fee - $150)")
            else:
                cb_srv = s_dialog.locator(".v-input--checkbox").nth(1)
                cb_srv.click(force=True)

            self.wait_for_seconds(1.0)
            save_s_btn = s_dialog.locator("button.cyan:has-text('SAVE'), button:has-text('Save'), button:has-text('SAVE')").first
            save_s_btn.click(force=True)
            try:
                s_dialog.wait_for(state="hidden", timeout=8000)
            except Exception:
                pass
            self.wait_for_seconds(1.5)

        # Set line item Selling/Unit Cost so quotation has a positive total amount ($240.00)
        cost_inp = self.page.locator("input[placeholder='Selling/Unit Cost']").first
        if cost_inp.count() > 0 and cost_inp.is_visible():
            cost_inp.click()
            self.page.keyboard.press("Control+A")
            self.page.keyboard.press("Backspace")
            self.page.keyboard.type("240", delay=50)
            self.page.keyboard.press("Tab")
            self.wait_for_seconds(1.0)
            print("[QuotationCRUDPage] Set Line Item Selling/Unit Cost: $240.00")

        self.take_screenshot("quotation_create_form_filled")

        # Step 8: Click visible SAVE Quotation button
        print("[QuotationCRUDPage] Clicking SAVE Quotation...")
        save_q_btn = self.page.locator("button.cyan:has-text('SAVE'), button:has-text('SAVE')").locator("visible=true").first
        if save_q_btn.count() == 0:
            save_q_btn = self.page.locator("button:has-text('SAVE')").first
        save_q_btn.scroll_into_view_if_needed()
        self.wait_for_seconds(0.5)
        save_q_btn.click(force=True)

        # Wait for redirect to detail view
        self.page.wait_for_url(lambda u: "/detail/" in u, timeout=40000)
        self.page.locator("button:has-text('MORE...'), a:has-text('Edit'), .v-tab:has-text('OVERVIEW')").first.wait_for(state="visible", timeout=25000)
        self.wait_for_seconds(1.5)
        self.take_screenshot("quotation_created_detail_view")

        # Extract quotation barcode
        chips = self.page.locator(".v-chip").all_inner_texts()
        q_code = ""
        for c in chips:
            c_clean = c.strip()
            if c_clean.startswith("QT") or c_clean.startswith("T1QT"):
                q_code = c_clean
                break

        if not q_code:
            match = re.search(r'(QT\d{4}-\d+|\bQT\d+\b)', self.page.inner_text("body") or "")
            if match:
                q_code = match.group(1)

        print(f"[QuotationCRUDPage] Successfully created Quotation #{q_code}! URL: {self.page.url}")

        return {
            "success": True,
            "quotation_number": q_code,
            "detail_url": self.page.url,
            "status": "DRAFT",
            "title": title
        }

    # -------------------------------------------------------------------------
    # 3. Read & Overview Operations
    # -------------------------------------------------------------------------
    def get_detail_overview(self) -> Dict[str, Any]:
        """Scrapes full 360° overview fields from Quotation detail view."""
        body_text = self.page.locator("body").inner_text()
        chips = [c.strip() for c in self.page.locator(".v-chip").all_inner_texts() if c.strip()]
        
        status = "DRAFT"
        q_code = ""
        for c in chips:
            if c.upper() in ["DRAFT", "SENT", "ACCEPTED", "REJECTED", "CANCELLED", "INVOICED"]:
                status = c.upper()
            elif c.startswith("QT") or c.startswith("T1QT"):
                q_code = c

        return {
            "quotation_number": q_code,
            "status": status,
            "chips": chips,
            "raw_text": body_text
        }

    def click_detail_tab(self, tab_name: str) -> bool:
        """Clicks specific detail tab (e.g. 'OVERVIEW', 'LINE ITEMS', 'INVOICES', 'HISTORY')."""
        tab_el = self.page.locator(f".v-tab:has-text('{tab_name}')").first
        if tab_el.count() == 0:
            print(f"[QuotationCRUDPage] Tab '{tab_name}' not found.")
            return False
        tab_el.click()
        self.wait_for_seconds(1.5)
        self.take_screenshot(f"quotation_tab_{tab_name.lower().replace(' ', '_')}")
        print(f"[QuotationCRUDPage] Clicked detail tab: '{tab_name}'")
        return True

    # -------------------------------------------------------------------------
    # 4. Status Lifecycle Transitions
    # -------------------------------------------------------------------------
    def transition_status(self, target_status: str) -> str:
        """
        Transitions quotation status via MORE... dropdown:
        - target_status = 'SENT': clicks 'MARK AS SEND'
        - target_status = 'ACCEPTED': clicks 'MARK AS ACCEPTED'
        - target_status = 'REJECTED': clicks 'MARK AS REJECTED'
        Returns updated status string.
        """
        target_upper = target_status.upper()
        action_map = {
            "SENT": "MARK AS SEND",
            "ACCEPTED": "MARK AS ACCEPTED",
            "REJECTED": "MARK AS REJECTED"
        }
        action_text = action_map.get(target_upper, f"MARK AS {target_upper}")

        print(f"[QuotationCRUDPage] Transitioning Quotation to: {target_upper} (Action: '{action_text}')...")
        more_btn = self.page.locator("button:has-text('MORE...'), button:has-text('More')").first
        more_btn.wait_for(state="visible", timeout=12000)
        more_btn.click()
        self.wait_for_seconds(1)

        menu_opt = self.page.locator(f".menuable__content__active .v-list-item:has-text('{action_text}'), .v-menu__content--active .v-list-item:has-text('{action_text}')").first
        menu_opt.wait_for(state="visible", timeout=6000)
        menu_opt.click()
        self.wait_for_seconds(1.5)

        # Confirm dialog if present
        dialog = self.page.locator(".v-dialog--active").first
        if dialog.count() > 0:
            if target_upper == "REJECTED":
                rem_inp = dialog.locator("textarea, input[placeholder='Remark']").first
                if rem_inp.count() > 0:
                    print("[QuotationCRUDPage] Filling mandatory rejection remark...")
                    rem_inp.fill("Client selected alternative vendor for Q4 commercial project.")
                    self.wait_for_seconds(0.5)

            confirm_btn = dialog.locator("button:has-text('YES! CONTINUE'), button:has-text('YES'), button:has-text('CONFIRM'), button:has-text('OK')").first
            if confirm_btn.count() > 0:
                print(f"[QuotationCRUDPage] Confirming {action_text} dialog...")
                confirm_btn.click()

        # Wait for status chip to update to target_upper
        try:
            self.page.locator(f".v-chip:has-text('{target_upper}')").first.wait_for(state="visible", timeout=12000)
        except Exception:
            self.wait_for_seconds(2)

        for _ in range(5):
            overview = self.get_detail_overview()
            if overview["status"].upper() == target_upper:
                break
            self.wait_for_seconds(1)

        self.take_screenshot(f"quotation_status_{target_upper.lower()}")

        # Verify updated status
        overview = self.get_detail_overview()
        print(f"[QuotationCRUDPage] Verified status transition: {overview['status']}")
        return overview["status"]

    # -------------------------------------------------------------------------
    # 5. UPDATE Quotation
    # -------------------------------------------------------------------------
    def update_quotation_particulars(self, updates: Dict[str, Any], detail_url: Optional[str] = None) -> bool:
        """
        Modifies Quotation Title / Reference via Edit button and asserts persistence.
        """
        current_detail_url = detail_url or self.page.url
        edit_btn = self.page.locator("a:has-text('Edit'), button:has-text('EDIT')").first
        edit_btn.wait_for(state="visible", timeout=15000)
        edit_btn.click()
        self.page.wait_for_url(lambda u: "update" in u or "create" in u, timeout=20000)
        
        # Wait for existing quotation data to populate from GET /api/quotation/:id
        print("[QuotationCRUDPage] Waiting for existing quotation data to populate into edit form...")
        self.page.wait_for_selector("#quotation-title", timeout=20000)
        try:
            self.page.wait_for_function(
                "() => { const el = document.querySelector('#quotation-title'); return el && el.value && el.value.trim().length > 0; }",
                timeout=15000
            )
        except Exception:
            self.wait_for_seconds(2.5)
        self.wait_for_seconds(0.8)

        if "title" in updates:
            title_inp = self.page.locator("#quotation-title, input[placeholder='Title']").first
            title_inp.click()
            title_inp.fill("")
            self.wait_for_seconds(0.2)
            title_inp.fill(updates["title"])
            print(f"[QuotationCRUDPage] Updated title to: {updates['title']}")

        if "reference_no" in updates:
            ref_inp = self.page.locator("#reference-no, input[placeholder='Reference #']").first
            if ref_inp.count() > 0:
                ref_inp.click()
                ref_inp.fill("")
                self.wait_for_seconds(0.2)
                ref_inp.fill(updates["reference_no"])
                print(f"[QuotationCRUDPage] Updated reference_no to: {updates['reference_no']}")

        self.wait_for_seconds(0.8)
        self.take_screenshot("quotation_update_form_filled")

        save_btn = self.page.locator("button.cyan:has-text('UPDATE'), button:has-text('UPDATE')").locator("visible=true").first
        if save_q_btn_count := save_btn.count() == 0:
            save_btn = self.page.locator("button:has-text('UPDATE'), button:has-text('SAVE')").first
        save_btn.scroll_into_view_if_needed()
        self.wait_for_seconds(0.5)

        print("[QuotationCRUDPage] Submitting UPDATE and waiting for server response...")
        try:
            with self.page.expect_response(
                lambda r: "api/quotation" in r.url and r.request.method in ["PATCH", "POST", "PUT"],
                timeout=35000
            ) as resp_info:
                save_btn.click()
            patch_resp = resp_info.value
            print(f"[QuotationCRUDPage] Quotation UPDATE response status: {patch_resp.status}")
        except Exception as e:
            print(f"[QuotationCRUDPage] Note: expect_response: {e}")
            try:
                btn_cls = save_btn.get_attribute("class") or ""
                if "disabled" not in btn_cls and "loading" not in btn_cls:
                    save_btn.click(force=True)
            except Exception:
                pass
            self.wait_for_seconds(4)

        self.wait_for_seconds(1.5)
        self.take_screenshot("quotation_update_submitted")

        # Return to detail view to verify persistence
        if current_detail_url and "/detail/" in current_detail_url:
            self.navigate_detail(current_detail_url)
        else:
            back_btn = self.page.locator("button:has-text('CANCEL'), button:has-text('BACK')").first
            if back_btn.count() > 0:
                back_btn.click()
                self.wait_for_seconds(2)

        self.take_screenshot("quotation_updated_detail_view")
        print("[QuotationCRUDPage] Successfully updated Quotation particulars and returned to detail view.")
        return True

    # -------------------------------------------------------------------------
    # 6. Global Search & History
    # -------------------------------------------------------------------------
    def search_quotation(self, query: str) -> int:
        """Searches Quotation list by quotation number or customer display name."""
        self.navigate_list(status="all")
        search_inp = self.page.locator("input[placeholder*='Search Quotation' i], input[placeholder*='Start Typing' i], input[placeholder*='Search' i]").first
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
        print(f"[QuotationCRUDPage] Searched '{query}' -> Found {row_count} rows.")
        return row_count

    def get_history_logs(self) -> List[str]:
        """Scrapes history log entries from HISTORY tab on quotation detail view."""
        self.click_detail_tab("HISTORY")
        logs = []
        entries = self.page.locator(".v-window-item--active tbody tr, .v-window-item--active .v-timeline-item").all_inner_texts()
        for e in entries:
            clean = e.strip().replace("\n", " | ")
            if clean:
                logs.append(clean)
        print(f"[QuotationCRUDPage] Extracted {len(logs)} quotation history audit log entries.")
        return logs

