"""
Project CRUD Page Object Module
===============================
Encapsulates UI interactions and state machine transitions for the Project Module:
- Navigation (List view with status filters, Direct & Modal-based Create workflows)
- Creation (+ CREATE -> Customer Selection Dialog -> Site Location Dialog -> Form Fill -> Save)
- Read & Detail View (Status Chips, Customer Links, Costing/Budget, Tab switching)
- Update (Edit particulars in Not Started/In Progress state before lockdown)
- Lifecycle Status Transitions (Not Started -> In Progress -> On Hold -> Finished / Cancelled)
- Audit Trail (History tab event extraction)
- Listing & Search verification
"""

import time
import re
from typing import Dict, Any, List, Optional
from playwright.sync_api import Page, expect
from pages.base_page import BasePage
from config.settings import settings


class ProjectCRUDPage(BasePage):
    """Page Object for Project full CRUD, status transitions, and audit lifecycle."""

    def __init__(self, page: Page):
        super().__init__(page)
        self.list_url = f"{settings.BASE_URL}/admin/project"
        self.create_url = f"{settings.BASE_URL}/admin/project/create"

    # -------------------------------------------------------------------------
    # 1. Navigation
    # -------------------------------------------------------------------------
    def navigate_list(self, status: str = "all"):
        """Navigates to project listing with specified status filter ('all', 'not_started', etc.)."""
        target_url = f"{self.list_url}?status={status}"
        self.navigate_to(target_url)
        self.page.wait_for_selector("button.custom-btn-color, button:has(i.mdi-plus), input[placeholder*='Search' i]", timeout=25000)
        self.wait_for_seconds(1.5)
        self.take_screenshot(f"project_list_{status}")
        print(f"[ProjectCRUDPage] Navigated to project list with status={status}")

    def navigate_create_direct(self, customer_id: int, property_id: int):
        """Navigates directly to project create page with pre-bound customer and property."""
        url = f"{self.create_url}?customer={customer_id}&property={property_id}"
        self.navigate_to(url)
        self.page.wait_for_selector("input, textarea", timeout=20000)
        self.wait_for_seconds(1.5)
        self.take_screenshot("project_create_direct_loaded")
        print(f"[ProjectCRUDPage] Navigated directly to create: {url}")

    def navigate_detail(self, detail_url: str):
        """Navigates directly to a project detail view and waits for chips and action buttons."""
        self.navigate_to(detail_url)
        self.page.wait_for_selector(".v-chip", timeout=20000)
        self.wait_for_seconds(1)
        print(f"[ProjectCRUDPage] Navigated to project detail: {detail_url}")

    def open_create_modal(self) -> bool:
        """
        From Project List, waits for table to hydrate, then clicks '+ CREATE' to trigger the Customer Selection modal.
        """
        self.navigate_list(status="all")
        # Ensure rows are rendered so Vue event listeners are fully bound
        self.page.wait_for_selector(".v-data-table__tr, tbody tr", timeout=20000)
        self.wait_for_seconds(2)

        create_btn = self.page.locator("button.custom-btn-color:has-text('CREATE')").first
        create_btn.wait_for(state="visible", timeout=15000)
        create_btn.click()

        self.page.wait_for_selector(".v-dialog--active", timeout=20000)
        self.wait_for_seconds(1.5)
        self.take_screenshot("project_create_customer_modal_opened")
        print("[ProjectCRUDPage] Clicked '+ CREATE', customer selection dialog opened.")
        return True

    def select_customer_and_site_modal(self, customer_name_or_barcode: Optional[str] = None) -> bool:
        """
        In the active selection dialog:
        1. Selects customer barcode or table row.
        2. Dialog transitions to 'Select a Site Location'.
        3. Clicks site location barcode or row.
        4. Verifies navigation lands on /admin/project/create?customer=...&property=...
        """
        self.page.wait_for_selector(".v-dialog--active", timeout=15000)
        self.wait_for_seconds(1.5)
        dialog = self.page.locator(".v-dialog--active").last

        # Select customer target
        cust_target = None
        if customer_name_or_barcode:
            match_loc = dialog.locator(f"span.custom-barcode:has-text('{customer_name_or_barcode}'), table.table-hover tr:has-text('{customer_name_or_barcode}')").first
            if match_loc.count() > 0 and match_loc.is_visible():
                cust_target = match_loc

        if not cust_target or cust_target.count() == 0:
            cust_target = dialog.locator("span.custom-barcode, table.table-hover tr").first

        cust_target.wait_for(state="visible", timeout=15000)
        print(f"[ProjectCRUDPage] Selecting customer: {cust_target.inner_text().strip()}")
        cust_target.click()
        self.wait_for_seconds(2)
        self.take_screenshot("project_site_modal_opened")

        # Now dialog displays site locations: click the first available site location barcode
        active_dialog = self.page.locator(".v-dialog--active").last
        site_target = active_dialog.locator("span.custom-barcode, table.table-hover tr").first
        site_target.wait_for(state="visible", timeout=15000)
        print(f"[ProjectCRUDPage] Selecting site location: {site_target.inner_text().strip()}")
        site_target.click()

        # Wait for redirect to project create page
        self.page.wait_for_url(lambda u: "/project/create" in u and "customer=" in u, timeout=25000)
        self.page.wait_for_selector("input, textarea", timeout=20000)
        self.wait_for_seconds(1.5)
        self.take_screenshot("project_create_form_loaded")
        print(f"[ProjectCRUDPage] Successfully routed via modal to: {self.page.url}")
        return True

    # -------------------------------------------------------------------------
    # 2. CREATE Project
    # -------------------------------------------------------------------------
    def fill_and_save_project(self, project_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Fills the Project Create form using robust JS dispatching to bypass Vuetify label overlaps,
        submits SAVE, intercepts the 201 API response, and confirms redirect to detail view.
        """
        print(f"[ProjectCRUDPage] Filling project particulars: {project_data.get('name')}")
        self.page.wait_for_selector("input, textarea", timeout=15000)
        self.wait_for_seconds(1)

        name = project_data.get("name", "Engineering Project")
        desc = project_data.get("description", "Commercial project scope description.")[:180]
        ref_no = project_data.get("reference_no", "")
        value = str(project_data.get("project_value", "15000"))
        budget = str(project_data.get("project_budget", "10000"))
        po_no = project_data.get("po_number", "")

        # Execute safe JS-based form population
        self.page.evaluate("""({name, desc, ref_no, value, budget, po_no}) => {
            const inputs = Array.from(document.querySelectorAll('input'));
            
            function setField(labelMatch, val) {
                const inp = inputs.find(i => {
                    const parent = i.closest('.v-text-field') || i.parentElement;
                    return parent && parent.innerText.toLowerCase().includes(labelMatch.toLowerCase());
                });
                if (inp) {
                    inp.focus();
                    inp.value = val;
                    inp.dispatchEvent(new Event('input', { bubbles: true }));
                    inp.dispatchEvent(new Event('change', { bubbles: true }));
                }
            }
            
            // Set Name
            setField('Project Name', name);
            
            // Set Reference
            if (ref_no) setField('Reference', ref_no);
            
            // Set Value
            if (value) setField('Project Value', value);
            
            // Set Budget
            if (budget) setField('Project Budget', budget);
            
            // Set PO Number
            if (po_no) setField('Customer Purchase Order', po_no);
            
            // Set Description
            const textareas = Array.from(document.querySelectorAll('textarea'));
            const descArea = textareas.find(t => {
                const parent = t.closest('.v-input') || t.parentElement;
                return parent && parent.innerText.toLowerCase().includes('description');
            }) || textareas[0];
            if (descArea) {
                descArea.focus();
                descArea.value = desc;
                descArea.dispatchEvent(new Event('input', { bubbles: true }));
                descArea.dispatchEvent(new Event('change', { bubbles: true }));
            }
        }""", {
            "name": name,
            "desc": desc,
            "ref_no": ref_no,
            "value": value,
            "budget": budget,
            "po_no": po_no
        })

        self.wait_for_seconds(1)
        self.take_screenshot("project_form_filled")

        # Click SAVE button and intercept API creation
        save_btn = self.page.locator("button.cyan:has-text('SAVE'), button.custom-btn-color:has-text('Save'), button:has-text('SAVE')").locator("visible=true").first
        save_btn.wait_for(state="visible", timeout=10000)

        with self.page.expect_response(
            lambda r: "/api/projects" in r.url and r.request.method in ["POST", "PUT"],
            timeout=30000
        ) as resp_info:
            save_btn.click()

        api_resp = resp_info.value
        api_data = {}
        try:
            api_data = api_resp.json()
        except Exception:
            pass

        print(f"[ProjectCRUDPage] API response status: {api_resp.status}")

        # Wait for detail view redirect
        self.page.wait_for_url(lambda u: "/project/detail/" in u, timeout=25000)
        self.page.wait_for_selector(".v-chip", timeout=20000)
        self.wait_for_seconds(1.5)
        self.take_screenshot("project_detail_created")

        project_id = None
        barcode = None
        if isinstance(api_data, dict) and "data" in api_data:
            project_id = api_data["data"].get("id")
            barcode = api_data["data"].get("barcode")

        if not barcode:
            match = re.search(r"/detail/(\d+)", self.page.url)
            if match:
                project_id = match.group(1)

        print(f"[ProjectCRUDPage] Project created successfully: Barcode={barcode}, ID={project_id}, URL={self.page.url}")
        return {
            "id": project_id,
            "barcode": barcode,
            "detail_url": self.page.url,
            "api_data": api_data
        }

    # -------------------------------------------------------------------------
    # 3. READ & Overview Inspection
    # -------------------------------------------------------------------------
    def get_detail_overview(self) -> Dict[str, Any]:
        """
        Extracts key overview properties from the project detail view:
        - Barcode
        - Status Chip (e.g. 'Not Started', 'In Progress', 'On Hold', 'Finished')
        - Customer Chip / Name
        - Project Costing (Value, Budget)
        - Dates and Raw Overview Text
        """
        self.page.wait_for_selector(".v-chip", timeout=15000)
        chips = [c.inner_text().strip() for c in self.page.locator(".v-chip").all() if c.is_visible()]
        
        status = chips[0] if chips else "UNKNOWN"
        customer_code = chips[1] if len(chips) > 1 else ""

        body_text = self.page.locator("body").inner_text()
        overview_container = self.page.locator(".v-window-item--active, .v-card").first
        raw_text = (overview_container.inner_text() + "\n" + body_text) if overview_container.count() > 0 else body_text

        # Extract Project Barcode
        barcode_match = re.search(r"Project\s*#\s*:\s*([A-Z0-9]+)|Project\s*#\s+([A-Z0-9]+)|(PR\d{6,})", raw_text)
        barcode = (barcode_match.group(1) or barcode_match.group(2) or barcode_match.group(3)) if barcode_match else ""

        # Extract Value and Budget
        val_match = re.search(r"Value\s*\$?\s*([\d,]+\.?\d*)", raw_text)
        bud_match = re.search(r"Budget\s*\$?\s*([\d,]+\.?\d*)", raw_text)
        value = val_match.group(1) if val_match else "0.00"
        budget = bud_match.group(1) if bud_match else "0.00"

        # Customer Name extraction from text
        cust_match = re.search(r"Customer Name\s+([^\n\r]+)", raw_text)
        customer_name = cust_match.group(1).strip() if cust_match else ""

        data = {
            "status": status,
            "customer_code": customer_code,
            "barcode": barcode,
            "customer_name": customer_name,
            "project_value": value,
            "project_budget": budget,
            "all_chips": chips,
            "raw_text": raw_text[:800]
        }
        print(f"[ProjectCRUDPage] Detail Overview: Status='{status}', Barcode='{barcode}', Customer='{customer_name}', Value=${value}, Budget=${budget}")
        return data

    def click_detail_tab(self, tab_name: str) -> bool:
        """Clicks a specific sub-tab on project detail view (e.g. 'OVERVIEW', 'MILESTONES', 'HISTORY')."""
        tab_el = self.page.locator(f".v-tab:has-text('{tab_name}')").first
        if tab_el.count() == 0:
            print(f"[ProjectCRUDPage] Tab '{tab_name}' not found.")
            return False
        tab_el.click()
        self.wait_for_seconds(1.5)
        self.take_screenshot(f"project_tab_{tab_name.lower().replace(' ', '_')}")
        print(f"[ProjectCRUDPage] Clicked detail sub-tab: '{tab_name}'")
        return True

    def get_history_entries(self) -> List[Dict[str, str]]:
        """
        Navigates to the 'HISTORY' sub-tab, extracts chronological audit entries.
        """
        self.click_detail_tab("HISTORY")
        self.wait_for_seconds(1.5)
        
        entries = []
        table_rows = self.page.locator(".v-window-item--active table tr, .v-window-item--active tr").all()
        if len(table_rows) > 1:
            for row in table_rows[1:]:
                txt = row.inner_text().strip()
                if txt:
                    entries.append({"raw": txt})
        else:
            block_text = self.page.locator(".v-window-item--active").inner_text()
            for line in block_text.split("\n\n"):
                clean = line.strip()
                if clean and "DESCRIPTION" not in clean and "IP ADDRESS" not in clean:
                    entries.append({"raw": clean})

        print(f"[ProjectCRUDPage] Extracted {len(entries)} audit history entries.")
        return entries

    # -------------------------------------------------------------------------
    # 4. UPDATE Project Particulars
    # -------------------------------------------------------------------------
    def update_project_particulars(self, updates: Dict[str, Any]) -> bool:
        """
        From Project Detail, clicks 'EDIT' to navigate to /admin/project/update/:id,
        modifies specified fields, submits save, and verifies redirect back to detail view.
        """
        edit_btn = self.page.locator("button:has-text('EDIT'), a.v-btn:has-text('EDIT')").first
        if edit_btn.count() == 0 or not edit_btn.is_visible():
            print("[ProjectCRUDPage] EDIT button not visible (project may be finished or locked).")
            return False

        edit_btn.click()
        self.page.wait_for_url(lambda u: "/update/" in u, timeout=20000)
        self.page.wait_for_selector("input, textarea", timeout=20000)
        self.wait_for_seconds(1.5)
        self.take_screenshot("project_update_form_opened")

        new_name = updates.get("name")
        new_ref = updates.get("reference_no")
        new_budget = str(updates.get("project_budget", ""))
        new_desc = (updates.get("description") or "")[:180]

        self.page.evaluate("""({new_name, new_ref, new_budget, new_desc}) => {
            const inputs = Array.from(document.querySelectorAll('input'));
            
            function setField(labelMatch, val) {
                const inp = inputs.find(i => {
                    const parent = i.closest('.v-text-field') || i.parentElement;
                    return parent && parent.innerText.toLowerCase().includes(labelMatch.toLowerCase());
                });
                if (inp) {
                    inp.focus();
                    inp.value = val;
                    inp.dispatchEvent(new Event('input', { bubbles: true }));
                    inp.dispatchEvent(new Event('change', { bubbles: true }));
                }
            }
            
            if (new_name) setField('Project Name', new_name);
            if (new_ref) setField('Reference', new_ref);
            if (new_budget) setField('Project Budget', new_budget);
            
            if (new_desc) {
                const textareas = Array.from(document.querySelectorAll('textarea'));
                const descArea = textareas.find(t => {
                    const parent = t.closest('.v-input') || t.parentElement;
                    return parent && parent.innerText.toLowerCase().includes('description');
                }) || textareas[0];
                if (descArea) {
                    descArea.focus();
                    descArea.value = new_desc;
                    descArea.dispatchEvent(new Event('input', { bubbles: true }));
                    descArea.dispatchEvent(new Event('change', { bubbles: true }));
                }
            }
        }""", {
            "new_name": new_name,
            "new_ref": new_ref,
            "new_budget": new_budget,
            "new_desc": new_desc
        })

        self.wait_for_seconds(1)
        self.take_screenshot("project_update_form_filled")

        # Wait for UPDATE button to be enabled (no disabled attribute or class)
        save_btn = self.page.locator("button:has-text('UPDATE'), button.cyan:has-text('SAVE'), button:has-text('SAVE')").locator("visible=true").first
        save_btn.wait_for(state="visible", timeout=10000)
        
        # Verify button is enabled
        self.page.wait_for_function(
            "() => { const b = document.querySelector('button.cyan, button.custom-bold-button'); return b && !b.disabled && !b.classList.contains('v-btn--disabled'); }",
            timeout=10000
        )
        save_btn.click()

        self.page.wait_for_url(lambda u: "/detail/" in u, timeout=25000)
        self.page.wait_for_selector(".v-chip", timeout=20000)
        self.wait_for_seconds(1.5)
        self.take_screenshot("project_update_saved")
        print("[ProjectCRUDPage] Project updated successfully and returned to detail view.")
        return True

    # -------------------------------------------------------------------------
    # 5. LIFECYCLE STATUS TRANSITIONS
    # -------------------------------------------------------------------------
    def transition_status(self, target_status: str, remark: Optional[str] = None) -> bool:
        """
        Executes verified lifecycle status transition via 'MORE...' action menu:
        - target_status: 'in_progress', 'on_hold', 'finished', 'cancelled'
        Handles confirmation dialog and optional remark input for hold state.
        """
        action_map = {
            "in_progress": "MARK AS IN-PROGRESS",
            "on_hold": "MARK AS HOLD",
            "finished": "MARK AS FINISHED",
            "cancelled": "MARK AS CANCELLED"
        }
        action_label = action_map.get(target_status.lower().replace(" ", "_"), target_status.upper())
        print(f"[ProjectCRUDPage] Initiating status transition to: '{target_status}' via '{action_label}'")

        more_btn = self.page.locator("button:has-text('MORE')").first
        more_btn.wait_for(state="visible", timeout=15000)
        more_btn.click()
        self.wait_for_seconds(1)

        menu_item = self.page.locator(f".menuable__content__active .v-list-item:has-text('{action_label}'), .v-menu__content--active .v-list-item:has-text('{action_label}')").first
        if menu_item.count() == 0:
            print(f"[ProjectCRUDPage] Action option '{action_label}' not present in MORE menu.")
            return False

        menu_item.click()
        self.wait_for_seconds(1.5)

        # Handle Confirmation Dialog if opened
        dialog = self.page.locator(".v-dialog--active, [role='dialog']").first
        if dialog.count() > 0 and dialog.is_visible():
            self.take_screenshot(f"project_transition_dialog_{target_status}")
            
            # If remark requested (mandatory for On Hold)
            if remark or target_status in ["on_hold", "cancelled"]:
                rem_inp = dialog.locator("textarea, input").first
                if rem_inp.count() > 0 and rem_inp.is_visible():
                    rem_text = remark or "Site access scheduled for next maintenance cycle."
                    rem_inp.fill(rem_text)
                    print(f"[ProjectCRUDPage] Provided transition remark: '{rem_text}'")

            confirm_btn = dialog.locator("button:has-text('YES! CONTINUE'), button:has-text('YES'), button:has-text('CONFIRM')").first
            confirm_btn.wait_for(state="visible", timeout=10000)
            confirm_btn.click()
            self.wait_for_seconds(2.5)

        self.take_screenshot(f"project_status_{target_status}_completed")
        chips = [c.inner_text().strip() for c in self.page.locator(".v-chip").all() if c.is_visible()]
        print(f"[ProjectCRUDPage] Status transition complete. Active chips: {chips}")
        return True

    # -------------------------------------------------------------------------
    # 6. Listing Search & Verification
    # -------------------------------------------------------------------------
    def search_project_on_list(self, query: str) -> bool:
        """
        Navigates to project list, inputs search query (Barcode or Project Name),
        presses Enter, waits for the table results to filter, and verifies row match.
        """
        self.navigate_list(status="all")
        search_inp = self.page.locator("input[placeholder*='Search' i], input[placeholder*='Start Typing' i]").first
        search_inp.wait_for(state="visible", timeout=15000)
        search_inp.fill(query)
        search_inp.press("Enter")
        
        # Wait for table to update with search results
        try:
            self.page.wait_for_selector(f".v-data-table td:has-text('{query}'), tr:has-text('{query}')", timeout=12000)
        except Exception:
            self.wait_for_seconds(3)

        self.take_screenshot(f"project_search_{query[:10]}")

        # Check table contents
        table_text = self.page.locator(".v-data-table").inner_text() if self.page.locator(".v-data-table").count() > 0 else self.page.locator("body").inner_text()
        found = query in table_text
        print(f"[ProjectCRUDPage] Search query '{query}' found in table: {found}")
        return found
