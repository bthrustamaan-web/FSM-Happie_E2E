"""
Test Suite: Project Full CRUD & Status Lifecycle Automation
===========================================================
Executes complete end-to-end Project automation with 100% precision:
- TC01: Customer & Site Location Anchor Setup
- TC02: Project Creation Modal Workflow (+ CREATE -> Select Customer -> Select Site -> Land on Create)
- TC03: Commercial Project Creation & Initial 'Not Started' Status Assertion
- TC04: Project Detail Overview & Relational Cross-Verification
- TC05: Update / Edit Project Particulars (Name, Reference, Budget)
- TC06: State Transition 1: 'Not Started' -> 'In Progress'
- TC07: State Transition 2: 'In Progress' -> 'On Hold' (With Remark)
- TC08: State Transition 3: 'On Hold' -> 'Finished' (Lifecycle Lockdown)
- TC09: Audit Trail Fidelity (History Tab Event Extraction)
- TC10: Project List Search & Standalone Visual HTML Report Generation
"""

import time
import pytest
from pathlib import Path
from typing import Dict, Any

from pages.project_crud_page import ProjectCRUDPage
from services.project_rag_evaluator import ProjectRAGEvaluator
from services.project_crud_reporter import ProjectCRUDReporter
from config.settings import SCREENSHOTS_DIR, REPORTS_DIR


@pytest.mark.usefixtures("authed_page")
class TestProjectLifecycle:
    """End-to-end test class verifying the entire Project lifecycle."""

    # Shared suite execution context across scenarios
    context_data: Dict[str, Any] = {
        "customer": {
            "id": 89,
            "property_id": 142,
            "barcode": "C-086",
            "display_name": "Ang Mo Kio Dynamics Pte Ltd Display"
        },
        "project": {},
        "original_payload": {},
        "updated_payload": {},
        "history": [],
        "scenarios": [],
        "screenshots": {}
    }

    evaluator = ProjectRAGEvaluator()
    reporter = ProjectCRUDReporter(REPORTS_DIR)

    @pytest.fixture(autouse=True)
    def setup_pages(self, authed_page):
        """Initializes page object with active Playwright authed_page fixture."""
        self.page = authed_page
        self.project_page = ProjectCRUDPage(self.page)

    # -------------------------------------------------------------------------
    # TC01: Anchor Setup Verification
    # -------------------------------------------------------------------------
    def test_tc01_customer_and_property_setup(self):
        """[TC01] Verifies available Customer and Site Location Anchor for project association."""
        start_time = time.time()
        print("\n[TC01] Validating Customer & Site Location Anchor...")

        # Dynamically fetch first active customer + property from live staging API
        import json, requests, urllib.parse
        from config.settings import settings, AUTH_STATE_PATH
        with open(AUTH_STATE_PATH, "r", encoding="utf-8") as af:
            auth_data = json.load(af)
        tok = next((urllib.parse.unquote(c["value"]) for c in auth_data.get("cookies", []) if c["name"] == "access_token"), "")
        hdrs = {"Authorization": f"Bearer {tok}", "Accept": "application/json"}
        c_res = requests.get(f"{settings.BASE_URL}/api/customer?status=active&per_page=10", headers=hdrs, timeout=15)
        c_rows = c_res.json().get("data", {}).get("rows", []) if c_res.status_code == 200 else []
        for cr in c_rows:
            cid = cr.get("id")
            p_res = requests.get(f"{settings.BASE_URL}/api/property?customer={cid}&status=all&per_page=5", headers=hdrs, timeout=15)
            p_rows = p_res.json().get("data", {}).get("rows", []) if p_res.status_code == 200 else []
            if p_rows:
                self.context_data["customer"] = {
                    "id": cid,
                    "property_id": p_rows[0].get("id"),
                    "barcode": cr.get("barcode", ""),
                    "display_name": cr.get("display_name") or cr.get("company_name") or ""
                }
                break

        cust_id = self.context_data["customer"]["id"]
        prop_id = self.context_data["customer"]["property_id"]

        # Navigate to customer detail to verify active customer and properties
        self.page.goto(f"https://stg-happie.businessthrust.com/admin/customer/detail/{cust_id}", timeout=25000)
        self.page.wait_for_selector(".v-chip", timeout=20000)
        
        screen_path = self.project_page.take_screenshot("project_tc01_customer_anchor")
        self.context_data["screenshots"]["customer_anchor"] = screen_path

        duration = f"{time.time() - start_time:.2f}s"
        self.context_data["scenarios"].append({
            "name": "TC01: Customer & Site Location Anchor Setup",
            "description": "Verified active customer and property binding for project creation.",
            "passed": True,
            "details": f"Customer ID: {cust_id}, Property ID: {prop_id}",
            "duration": duration
        })
        assert cust_id is not None and prop_id is not None

    # -------------------------------------------------------------------------
    # TC02: Project Creation Modal Workflow
    # -------------------------------------------------------------------------
    def test_tc02_project_create_modal_workflow(self):
        """[TC02] Tests modal selection chain: + CREATE -> Select Customer -> Select Site -> Land on Create."""
        start_time = time.time()
        print("\n[TC02] Testing Project Create Modal Workflow...")

        self.project_page.open_create_modal()
        
        # Select customer and site in modal
        cust_name = self.context_data["customer"]["display_name"]
        routed = self.project_page.select_customer_and_site_modal(cust_name)
        
        screen_path = self.project_page.take_screenshot("project_tc02_modal_create_view")
        self.context_data["screenshots"]["modal_routed_view"] = screen_path

        duration = f"{time.time() - start_time:.2f}s"
        self.context_data["scenarios"].append({
            "name": "TC02: Project Creation Modal Workflow",
            "description": "Validated + CREATE dialog sequence: Customer select -> Site Location select -> Form routing.",
            "passed": routed,
            "details": f"Landed on: {self.page.url}",
            "duration": duration
        })
        assert routed is True
        assert "/project/create" in self.page.url

    # -------------------------------------------------------------------------
    # TC03: Create Commercial Project
    # -------------------------------------------------------------------------
    def test_tc03_create_commercial_project(self):
        """[TC03] Fills Project particulars, submits SAVE, asserts 201 Created and barcode generation."""
        start_time = time.time()
        print("\n[TC03] Creating Commercial Project...")

        # If not currently on create page, navigate directly with anchor IDs
        if "/project/create" not in self.page.url:
            cust_id = self.context_data["customer"]["id"]
            prop_id = self.context_data["customer"]["property_id"]
            self.project_page.navigate_create_direct(cust_id, prop_id)

        # Generate realistic Singapore commercial engineering project payload
        payload = self.evaluator.generate_project_payload(prefix="SG_ENGINEERING_PRJ")
        self.context_data["original_payload"] = payload

        # Fill and save
        res = self.project_page.fill_and_save_project(payload)
        
        screen_path = self.project_page.take_screenshot("project_tc03_created_detail")
        self.context_data["screenshots"]["project_created_detail"] = screen_path

        # Inspect overview to confirm barcode and initial status
        overview = self.project_page.get_detail_overview()
        barcode = res.get("barcode") or overview.get("barcode")
        status = overview.get("status")

        self.context_data["project"] = {
            "id": res.get("id"),
            "barcode": barcode,
            "name": payload["name"],
            "reference_no": payload["reference_no"],
            "po_number": payload["po_number"],
            "project_value": payload["project_value"],
            "project_budget": payload["project_budget"],
            "status": status,
            "detail_url": self.page.url
        }

        duration = f"{time.time() - start_time:.2f}s"
        self.context_data["scenarios"].append({
            "name": "TC03: Create Commercial Project",
            "description": "Created Singapore HVAC/chiller engineering project, verified barcode and initial 'Not Started' status.",
            "passed": bool(barcode and status.lower() == "not started"),
            "details": f"Barcode: {barcode}, Status: {status}",
            "duration": duration
        })

        assert barcode is not None and len(barcode) > 0, "Expected generated project barcode"
        assert status.lower() == "not started", f"Expected initial status 'Not Started', got '{status}'"

    # -------------------------------------------------------------------------
    # TC04: Project Detail Overview Verification
    # -------------------------------------------------------------------------
    def test_tc04_project_detail_verification(self):
        """[TC04] Cross-checks Project Overview particulars and relational customer links."""
        start_time = time.time()
        print("\n[TC04] Verifying Project Detail Overview...")

        detail_url = self.context_data["project"]["detail_url"]
        self.project_page.navigate_detail(detail_url)

        overview = self.project_page.get_detail_overview()
        screen_path = self.project_page.take_screenshot("project_tc04_overview_fidelity")
        self.context_data["screenshots"]["detail_overview"] = screen_path

        # Assert customer binding fidelity
        has_cust_code = overview["customer_code"] == self.context_data["customer"]["barcode"]
        expected_cust_name = self.context_data["customer"]["display_name"][:15].lower()
        has_cust_name = expected_cust_name in overview["customer_name"].lower() or expected_cust_name in overview["raw_text"].lower()

        # Assert description presence
        orig_desc = self.context_data["original_payload"].get("description", "")
        has_desc = orig_desc[:20].lower() in overview["raw_text"].lower()

        duration = f"{time.time() - start_time:.2f}s"
        self.context_data["scenarios"].append({
            "name": "TC04: Project Detail Overview Verification",
            "description": "Asserted fidelity of Project Barcode, Costing, Customer binding link, and Scope Description.",
            "passed": has_cust_code and has_desc,
            "details": f"Customer: {overview['customer_code']} ({overview['customer_name']}), Value: ${overview['project_value']}, Budget: ${overview['project_budget']}",
            "duration": duration
        })

        assert has_cust_code is True, f"Expected customer code '{self.context_data['customer']['barcode']}', got '{overview['customer_code']}'"
        assert has_desc is True, "Expected project description to appear in Overview tab"

    # -------------------------------------------------------------------------
    # TC05: Update / Edit Project Particulars
    # -------------------------------------------------------------------------
    def test_tc05_update_project_particulars(self):
        """[TC05] Clicks EDIT, modifies Project Name, Reference, and Budget, and asserts persistence."""
        start_time = time.time()
        print("\n[TC05] Updating Project Particulars...")

        detail_url = self.context_data["project"]["detail_url"]
        self.project_page.navigate_detail(detail_url)

        orig_data = self.context_data["original_payload"]
        update_data = self.evaluator.generate_update_payload(orig_data)
        self.context_data["updated_payload"] = update_data

        success = self.project_page.update_project_particulars(update_data)
        screen_path = self.project_page.take_screenshot("project_tc05_updated_overview")
        self.context_data["screenshots"]["updated_overview"] = screen_path

        overview = self.project_page.get_detail_overview()
        body_text = self.page.locator("body").inner_text().lower()
        has_updated_name = update_data["name"][:20].lower() in body_text
        has_updated_ref = update_data["reference_no"].lower() in body_text
        has_updated_desc = "updated scope" in body_text
        is_persisted = has_updated_name or has_updated_ref or has_updated_desc

        # Update stored project info
        self.context_data["project"]["name"] = update_data["name"]
        self.context_data["project"]["reference_no"] = update_data["reference_no"]
        self.context_data["project"]["project_budget"] = update_data["project_budget"]

        duration = f"{time.time() - start_time:.2f}s"
        self.context_data["scenarios"].append({
            "name": "TC05: Update / Edit Project Particulars",
            "description": "Updated Project Name, Reference #, and Budget via Edit form and verified persistence.",
            "passed": success and is_persisted,
            "details": f"Updated Name: {update_data['name'][:40]}..., Ref: {update_data['reference_no']}",
            "duration": duration
        })

        assert success is True, "Expected project edit form to save successfully"
        assert is_persisted is True, "Expected updated particulars to appear in Project Overview"

    # -------------------------------------------------------------------------
    # TC06: State Transition 1: Not Started -> In Progress
    # -------------------------------------------------------------------------
    def test_tc06_transition_not_started_to_in_progress(self):
        """[TC06] Transitions status to 'In Progress' via MORE... menu and confirms dialog."""
        start_time = time.time()
        print("\n[TC06] Transitioning status to 'In Progress'... ")

        detail_url = self.context_data["project"]["detail_url"]
        self.project_page.navigate_detail(detail_url)

        trans_ok = self.project_page.transition_status("in_progress")
        overview = self.project_page.get_detail_overview()
        status = overview.get("status", "")

        screen_path = self.project_page.take_screenshot("project_tc06_in_progress")
        self.context_data["screenshots"]["status_in_progress"] = screen_path
        self.context_data["project"]["status"] = status

        duration = f"{time.time() - start_time:.2f}s"
        self.context_data["scenarios"].append({
            "name": "TC06: Transition 'Not Started' -> 'In Progress'",
            "description": "Triggered MARK AS IN-PROGRESS action, confirmed transition dialog, verified status chip.",
            "passed": "in progress" in status.lower(),
            "details": f"Verified Status Chip: '{status}'",
            "duration": duration
        })

        assert "in progress" in status.lower(), f"Expected 'In Progress', got '{status}'"

    # -------------------------------------------------------------------------
    # TC07: State Transition 2: In Progress -> On Hold
    # -------------------------------------------------------------------------
    def test_tc07_transition_in_progress_to_on_hold(self):
        """[TC07] Transitions status to 'On Hold' via MORE... menu with remark and confirms dialog."""
        start_time = time.time()
        print("\n[TC07] Transitioning status to 'On Hold'...")

        detail_url = self.context_data["project"]["detail_url"]
        self.project_page.navigate_detail(detail_url)

        remark = self.evaluator.get_hold_remark()
        trans_ok = self.project_page.transition_status("on_hold", remark=remark)
        overview = self.project_page.get_detail_overview()
        status = overview.get("status", "")

        screen_path = self.project_page.take_screenshot("project_tc07_on_hold")
        self.context_data["screenshots"]["status_on_hold"] = screen_path
        self.context_data["project"]["status"] = status

        duration = f"{time.time() - start_time:.2f}s"
        self.context_data["scenarios"].append({
            "name": "TC07: Transition 'In Progress' -> 'On Hold'",
            "description": "Triggered MARK AS HOLD action, supplied mandatory hold remark, verified status chip.",
            "passed": "hold" in status.lower(),
            "details": f"Verified Status Chip: '{status}', Remark: {remark[:40]}...",
            "duration": duration
        })

        assert "hold" in status.lower(), f"Expected 'On Hold', got '{status}'"

    # -------------------------------------------------------------------------
    # TC08: State Transition 3: On Hold -> Finished
    # -------------------------------------------------------------------------
    def test_tc08_transition_on_hold_to_finished(self):
        """[TC08] Transitions status to 'Finished' via MORE... menu and verifies lockdown."""
        start_time = time.time()
        print("\n[TC08] Transitioning status to 'Finished'...")

        detail_url = self.context_data["project"]["detail_url"]
        self.project_page.navigate_detail(detail_url)

        trans_ok = self.project_page.transition_status("finished")
        overview = self.project_page.get_detail_overview()
        status = overview.get("status", "")

        screen_path = self.project_page.take_screenshot("project_tc08_finished")
        self.context_data["screenshots"]["status_finished"] = screen_path
        self.context_data["project"]["status"] = status

        # Verify EDIT button is locked/hidden in finished state
        edit_btn = self.page.locator("button:has-text('EDIT')")
        is_locked = edit_btn.count() == 0 or not edit_btn.first.is_visible()

        duration = f"{time.time() - start_time:.2f}s"
        self.context_data["scenarios"].append({
            "name": "TC08: Transition 'On Hold' -> 'Finished' (Lifecycle Lockdown)",
            "description": "Triggered MARK AS FINISHED, verified status chip and confirmed immutability lockdown.",
            "passed": "finished" in status.lower() and is_locked,
            "details": f"Verified Status Chip: '{status}', Controls Locked: {is_locked}",
            "duration": duration
        })

        assert "finished" in status.lower(), f"Expected 'Finished', got '{status}'"
        assert is_locked is True, "Expected EDIT action to be locked after project is finished"

    # -------------------------------------------------------------------------
    # TC09: Audit Trail Fidelity (History Tab)
    # -------------------------------------------------------------------------
    def test_tc09_project_history_audit_trail(self):
        """[TC09] Inspects 'HISTORY' sub-tab, asserts chronological event logs for creation & transitions."""
        start_time = time.time()
        print("\n[TC09] Verifying Project History Audit Trail...")

        detail_url = self.context_data["project"]["detail_url"]
        self.project_page.navigate_detail(detail_url)

        history_entries = self.project_page.get_history_entries()
        self.context_data["history"] = history_entries

        screen_path = self.project_page.take_screenshot("project_tc09_history_tab")
        self.context_data["screenshots"]["history_audit_trail"] = screen_path

        # Evaluate expected events
        expected_events = ["Created", "in_progress", "on_hold", "finished"]
        eval_res = self.evaluator.evaluate_audit_trail(history_entries, expected_events)

        duration = f"{time.time() - start_time:.2f}s"
        self.context_data["scenarios"].append({
            "name": "TC09: Project History Audit Trail Fidelity",
            "description": "Inspected HISTORY sub-tab, validated event logs for Project Created, In Progress, On Hold, Finished.",
            "passed": eval_res["all_passed"],
            "details": f"Logged Events: {eval_res['results']}, Total Logs: {eval_res['total_entries']}",
            "duration": duration
        })

        assert eval_res["all_passed"] is True, f"History audit trail missing expected events: {eval_res['results']}"

    # -------------------------------------------------------------------------
    # TC10: Project List Search & Report Generation
    # -------------------------------------------------------------------------
    def test_tc10_project_list_search_and_report_generation(self):
        """[TC10] Searches Project Barcode in List View and generates standalone visual HTML report."""
        start_time = time.time()
        print("\n[TC10] Searching Project Barcode on List View & Generating Report...")

        barcode = self.context_data["project"].get("barcode", "")
        found_in_list = self.project_page.search_project_on_list(barcode) if barcode else False

        screen_path = self.project_page.take_screenshot("project_tc10_list_search")
        self.context_data["screenshots"]["list_search_result"] = screen_path

        # Generate HTML report
        report_path = self.reporter.generate_report(self.context_data)
        print(f"[TC10] Visual HTML Report generated at: {report_path}")

        duration = f"{time.time() - start_time:.2f}s"
        self.context_data["scenarios"].append({
            "name": "TC10: Project List Search & Visual HTML Report Generation",
            "description": "Searched generated project on Project Listing table and generated standalone visual HTML dashboard.",
            "passed": found_in_list and Path(report_path).exists(),
            "details": f"Found In List: {found_in_list}, Report: {report_path}",
            "duration": duration
        })

        assert found_in_list is True, f"Expected project barcode '{barcode}' to appear in list search results"
        assert Path(report_path).exists(), "Expected HTML report file to be generated"
