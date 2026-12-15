"""
Happie FSM Full-System API HTTP 200 Verification Suite
======================================================
Verifies all active read-only Happie FSM REST endpoints across Auth & Users,
Settings & Config, Customer & CRM, Sales & Billing, Catalog & Assets,
Calendar & Visits, FSM Operations & Reports, and Info-Tech Integration
return HTTP 200 OK with valid responses.

Generates `reports/api_health_200_report.html` and `reports/api_health_results.json`.
"""

import json
import time
import urllib.parse
from pathlib import Path
from typing import Dict, Any, List, Tuple
import pytest
import requests

from config.settings import settings
from services.api_health_reporter import ApiHealthReporter

_API_AUDIT_RESULTS: List[Dict[str, Any]] = []


def _extract_first_id(auth_headers: dict, endpoint: str, default_id: int = 1) -> int:
    """Safely extracts the first available record ID from a Happie list endpoint."""
    try:
        res = requests.get(f"{settings.BASE_URL}{endpoint}", headers=auth_headers, timeout=15)
        if res.status_code == 200:
            body = res.json()
            rows = []
            if isinstance(body, dict):
                if isinstance(body.get("rows"), list):
                    rows = body["rows"]
                elif isinstance(body.get("data"), dict) and isinstance(body["data"].get("rows"), list):
                    rows = body["data"]["rows"]
                elif isinstance(body.get("data"), list):
                    rows = body["data"]
            if rows and isinstance(rows[0], dict) and rows[0].get("id"):
                return int(rows[0]["id"])
    except Exception:
        pass
    return default_id


@pytest.fixture(scope="module")
def api_headers() -> dict:
    with open("auth_state.json", "r", encoding="utf-8") as f:
        auth = json.load(f)
    token = None
    for c in auth.get("cookies", []):
        if c["name"] == "access_token":
            token = urllib.parse.unquote(c["value"])
            break
    assert token, "Missing access_token in auth_state.json"
    return {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
        "Content-Type": "application/json",
    }


@pytest.fixture(scope="module")
def live_entity_ids(api_headers: dict) -> Dict[str, int]:
    """Resolves valid live primary IDs across core Happie modules."""
    return {
        "customer": _extract_first_id(api_headers, "/api/customer?status=all&per_page=5", 1),
        "property": _extract_first_id(api_headers, "/api/property?status=all&per_page=5", 1),
        "quotation": _extract_first_id(api_headers, "/api/quotation?status=all&per_page=5", 1),
        "invoice": _extract_first_id(api_headers, "/api/invoice?status=all&per_page=5", 1),
        "payment": _extract_first_id(api_headers, "/api/payment?status=all&per_page=5", 1),
        "product": _extract_first_id(api_headers, "/api/product?status=all&per_page=5", 1),
        "service": _extract_first_id(api_headers, "/api/service?status=all&per_page=5", 1),
        "parts": _extract_first_id(api_headers, "/api/parts?status=all&per_page=5", 1),
        "engineer": _extract_first_id(
            api_headers,
            "/api/engineer?current_page=1&per_page=5&team=0&entity=0&filter_date_type=appointment&status=all",
            1,
        ),
        "projects": _extract_first_id(api_headers, "/api/projects?status=all&per_page=5", 1),
        "supplier": _extract_first_id(api_headers, "/api/supplier?status=all&per_page=5", 1),
        "infotech_log": _extract_first_id(api_headers, "/api/infotech/logs?per_page=5", 1),
    }


@pytest.fixture(scope="module", autouse=True)
def emit_api_health_report():
    _API_AUDIT_RESULTS.clear()
    yield
    if _API_AUDIT_RESULTS:
        reporter = ApiHealthReporter(Path("reports"))
        report_path = reporter.generate_report(_API_AUDIT_RESULTS, "api_health_200_report.html")
        print(f"\n[ApiHealthReporter] Generated API 200 Health Report ({len(_API_AUDIT_RESULTS)} cases) -> {report_path.resolve()}")


def _title_for(path: str) -> str:
    clean = path.split("?")[0].replace("/api/", "").replace("{id}", "Detail")
    return " ".join(part.capitalize() for part in clean.replace("/", " / ").replace("-", " ").replace("_", " ").split())


# Curated Full-FSM Read-Only GET Endpoint Catalog (excludes all state-mutating / disconnect routes)
_RAW_MATRIX: List[Tuple[str, str, str, str]] = [
    # 1. Auth & Users
    ("Auth & Users", "Verify Auth Session", "/api/auth/verify", ""),
    ("Auth & Users", "Global App Configuration", "/api/configuration", ""),
    ("Auth & Users", "Custom Field Modules", "/api/module/all-modules", ""),
    ("Auth & Users", "Notifications Feed (Unread/All)", "/api/notifications", ""),
    ("Auth & Users", "Web Notifications Feed", "/api/all-web-notifications", ""),
    ("Auth & Users", "Business Entities Directory", "/api/getEntities", ""),
    ("Auth & Users", "User Designations List", "/api/get-user-designation", ""),
    ("Auth & Users", "Sales Representatives List", "/api/get-sales-representative", ""),
    ("Auth & Users", "Permissions Matrix", "/api/permission", ""),
    ("Auth & Users", "User Roles (Legacy)", "/api/role", ""),
    ("Auth & Users", "User Role Catalog", "/api/user-role", ""),
    ("Auth & Users", "User Role New Catalog", "/api/user-role-new", ""),
    ("Auth & Users", "List Users (Paginated)", "/api/user?status=all&per_page=5", ""),
    ("Auth & Users", "User Directory Search List", "/api/user-list?status=all&per_page=5", ""),

    # 2. Settings & Master Config
    ("Settings & Config", "Company Branding Setting", "/api/setting/branding", ""),
    ("Settings & Config", "All System Tags", "/api/setting/all-tags", ""),
    ("Settings & Config", "Quotation Default Setting", "/api/setting/quotation", ""),
    ("Settings & Config", "Quotation Validity Setting", "/api/setting/validity/quotation", ""),
    ("Settings & Config", "Active Slots Setting", "/api/setting/active-slotes", ""),
    ("Settings & Config", "Autocompletes Setting", "/api/setting/autocompletes", ""),
    ("Settings & Config", "Calendar Setting List", "/api/setting/calendar-setting-list", ""),
    ("Settings & Config", "Company Setting", "/api/setting/company", ""),
    ("Settings & Config", "Customer Module Setting", "/api/setting/customer", ""),
    ("Settings & Config", "Customer Asset Setting", "/api/setting/customer-asset", ""),
    ("Settings & Config", "Customer Payment Terms Setting", "/api/setting/customer-payment-terms", ""),
    ("Settings & Config", "Delivery Methods Setting", "/api/setting/delivery-methods", ""),
    ("Settings & Config", "Engineer Module Setting", "/api/setting/engineer", ""),
    ("Settings & Config", "Entity Setting", "/api/setting/entity", ""),
    ("Settings & Config", "Equipment Setting", "/api/setting/equipment", ""),
    ("Settings & Config", "Equipment Location Setting", "/api/setting/equipment-location", ""),
    ("Settings & Config", "All Units Setting", "/api/setting/get-all-unit", ""),
    ("Settings & Config", "Countries Dictionary Setting", "/api/setting/get-country", ""),
    ("Settings & Config", "Header Footer Setting", "/api/setting/header-footer", ""),
    ("Settings & Config", "Invoice Module Setting", "/api/setting/invoice", ""),
    ("Settings & Config", "Invoice Locking Setting", "/api/setting/invoice-locking", ""),
    ("Settings & Config", "Job Module Setting", "/api/setting/job", ""),
    ("Settings & Config", "Leave Module Setting", "/api/setting/leave", ""),
    ("Settings & Config", "Lock Dates Setting", "/api/setting/lock-dates", ""),
    ("Settings & Config", "Setting Models Directory", "/api/setting/models", ""),
    ("Settings & Config", "Outlet Setting", "/api/setting/outlet", ""),
    ("Settings & Config", "Own Asset Setting", "/api/setting/own-asset", ""),
    ("Settings & Config", "Spare Part Setting", "/api/setting/part", ""),
    ("Settings & Config", "Payment Mode Setting", "/api/setting/payment-mode", ""),
    ("Settings & Config", "Product Setting", "/api/setting/product", ""),
    ("Settings & Config", "Product Brand Setting", "/api/setting/product-brand", ""),
    ("Settings & Config", "Product Category Setting", "/api/setting/product-category", ""),
    ("Settings & Config", "Product Manufacturer Setting", "/api/setting/product-manufacturer", ""),
    ("Settings & Config", "Product Specialist Setting", "/api/setting/product-specialist", ""),
    ("Settings & Config", "Product Unit Setting", "/api/setting/product-unit", ""),
    ("Settings & Config", "Property / Site Setting", "/api/setting/property", ""),
    ("Settings & Config", "Service Module Setting", "/api/setting/service", ""),
    ("Settings & Config", "Supplier Module Setting", "/api/setting/supplier", ""),
    ("Settings & Config", "Zones Setting", "/api/setting/zones", ""),
    ("Settings & Config", "Incident Report Setting", "/api/incident-report/setting", ""),

    # 3. Customer & CRM
    ("Customer & CRM", "List Customers", "/api/customer?status=all&per_page=5", ""),
    ("Customer & CRM", "Get Customer Detail", "/api/customer/{id}", "customer"),
    ("Customer & CRM", "Customer Dropdown List", "/api/customer-list", ""),
    ("Customer & CRM", "Customer Group List", "/api/customer/group-list", ""),
    ("Customer & CRM", "Customer Form Options", "/api/customer/options", ""),
    ("Customer & CRM", "Customer Service Forms", "/api/customer/service-forms", ""),
    ("Customer & CRM", "Customer Categories", "/api/categories/customer", ""),
    ("Customer & CRM", "Customer Filter List", "/api/filter-customer", ""),
    ("Customer & CRM", "Customer Designations", "/api/get-customer-designation", ""),
    ("Customer & CRM", "Customer Attached Documents", "/api/documents/4/{id}", "customer"),
    ("Customer & CRM", "List Site Locations (Properties)", "/api/property?status=all&per_page=5", ""),
    ("Customer & CRM", "Get Property Detail", "/api/property/{id}", "property"),
    ("Customer & CRM", "Customer Linked Properties", "/api/property?customer={id}&status=all&per_page=5", "customer"),
    ("Customer & CRM", "PIC Address Lookup", "/api/pic-address", ""),
    ("Customer & CRM", "Lead Options", "/api/lead/options", ""),
    ("Customer & CRM", "Lead Status Taxonomy", "/api/leads/status", ""),
    ("Customer & CRM", "List Enquiries", "/api/enquiry?status=all&per_page=5", ""),
    ("Customer & CRM", "Enquiry Form Options", "/api/enquiry/options", ""),
    ("Customer & CRM", "Enquiry Analytics Chart Data", "/api/enquiry-chart-data", ""),

    # 4. Sales & Billing
    ("Sales & Billing", "List Quotations", "/api/quotation?status=all&per_page=5", ""),
    ("Sales & Billing", "Get Quotation Detail", "/api/quotation/{id}", "quotation"),
    ("Sales & Billing", "Quotation Status Taxonomy", "/api/quotation/status", ""),
    ("Sales & Billing", "Quotation Calendar Feed", "/api/quotation/calendar", ""),
    ("Sales & Billing", "List Contracts", "/api/contract?status=all&per_page=5", ""),
    ("Sales & Billing", "Contract Calendar Feed", "/api/contract/calendar", ""),
    ("Sales & Billing", "Sales Contract List", "/api/sales_contract", ""),
    ("Sales & Billing", "List Invoices", "/api/invoice?status=all&per_page=5", ""),
    ("Sales & Billing", "Get Invoice Detail (v1)", "/api/invoice-v1/{id}", "invoice"),
    ("Sales & Billing", "Invoice Status Taxonomy", "/api/invoice/status", ""),
    ("Sales & Billing", "Invoice Options", "/api/invoice/options", ""),
    ("Sales & Billing", "Invoice Counters", "/api/invoice_count", ""),
    ("Sales & Billing", "List Payments", "/api/payment", ""),
    ("Sales & Billing", "Get Payment Detail", "/api/payment/{id}", "payment"),
    ("Sales & Billing", "Payment Status Taxonomy", "/api/payment/status", ""),
    ("Sales & Billing", "Payment Mode Options", "/api/payment/options?attribute[]=payment_modes", ""),
    ("Sales & Billing", "List Payment Refunds", "/api/payment-refunds?status=all&per_page=5", ""),
    ("Sales & Billing", "List Credit Notes", "/api/credit-note?status=all&per_page=10", ""),
    ("Sales & Billing", "List Purchase Orders", "/api/purchase-order?status=all&per_page=5", ""),
    ("Sales & Billing", "Purchase Order Options", "/api/purchase-order/options", ""),
    ("Sales & Billing", "Purchase Order Status", "/api/purchase-order/status", ""),
    ("Sales & Billing", "Shopping / Billing Carts", "/api/all-carts", ""),

    # 5. Catalog & Assets
    ("Catalog & Assets", "List Products", "/api/product?status=all&per_page=5", ""),
    ("Catalog & Assets", "Get Product Detail", "/api/product/{id}", "product"),
    ("Catalog & Assets", "Trending Products", "/api/trending-products", ""),
    ("Catalog & Assets", "Product Line Items", "/api/product/get-line-items", ""),
    ("Catalog & Assets", "Product Line Products", "/api/product/get-line-products", ""),
    ("Catalog & Assets", "Line Item Properties", "/api/line-item-property", ""),
    ("Catalog & Assets", "Stock Adjustments List", "/api/product/adjustment?status=all&per_page=5", ""),
    ("Catalog & Assets", "Goods Serial Numbers", "/api/all-serial-number/goods", ""),
    ("Catalog & Assets", "Parts Serial Numbers", "/api/all-serial-number/parts", ""),
    ("Catalog & Assets", "List Services", "/api/service?status=all&per_page=5", ""),
    ("Catalog & Assets", "Get Service Detail", "/api/service/{id}", "service"),
    ("Catalog & Assets", "List Spare Parts", "/api/parts?status=all&per_page=5", ""),
    ("Catalog & Assets", "Get Spare Part Detail", "/api/parts/{id}", "parts"),
    ("Catalog & Assets", "Parts Quick Dropdown List", "/api/part-list", ""),
    ("Catalog & Assets", "Equipment List", "/api/equipment?status=all&per_page=5", ""),
    ("Catalog & Assets", "Company Own Assets List", "/api/equipment?current_page=1&per_page=50&entity=0&filter_type=main_company&filter_date_type=appointment&equip_type=asset&status=all", ""),
    ("Catalog & Assets", "Customer Assets List", "/api/equipment?current_page=1&per_page=50&entity=0&filter_type=main_customer&filter_date_type=appointment&status=all", ""),
    ("Catalog & Assets", "Equipment Dropdown Catalog", "/api/equipment-list", ""),
    ("Catalog & Assets", "Equipment Form Options", "/api/equipment/options", ""),
    ("Catalog & Assets", "Equipment Warranties Link", "/api/equipment/warranty", ""),
    ("Catalog & Assets", "Equipment Preventive Maint Link", "/api/equipment/preventive-maintenances", ""),

    # 6. Calendar & Visits
    ("Calendar & Visits", "Unified Master Calendar", "/api/all/calendar", ""),
    ("Calendar & Visits", "Calendar Customer Filter", "/api/calendar/filter-customer", ""),
    ("Calendar & Visits", "Calendar Ticket Filter", "/api/calendar/filter-ticket", ""),
    ("Calendar & Visits", "Calendar Open Visits", "/api/calendar/open-visits", ""),
    ("Calendar & Visits", "Calendar Resource Events", "/api/calendar/resource-events", ""),
    ("Calendar & Visits", "Calendar Scheduled Visits", "/api/calendar/visits", ""),
    ("Calendar & Visits", "Calendar Working Engineers", "/api/calendar/working-engineers", ""),
    ("Calendar & Visits", "Resource Calendar Resources", "/api/resource-calendar/resources", ""),
    ("Calendar & Visits", "List All Jobs", "/api/job/list-all", ""),
    ("Calendar & Visits", "Job Types Dictionary", "/api/get-job-type", ""),
    ("Calendar & Visits", "Job Chart Analytics", "/api/jobs-chart-data", ""),
    ("Calendar & Visits", "Job Service Forms", "/api/job/service-forms", ""),
    ("Calendar & Visits", "Visits Summary List", "/api/visits", ""),
    ("Calendar & Visits", "Visit Dropdown List", "/api/visit-list", ""),
    ("Calendar & Visits", "Internal Visits", "/api/internal/visits", ""),
    ("Calendar & Visits", "Related Visits", "/api/related/visits", ""),
    ("Calendar & Visits", "Visit Counts", "/api/visit/counts", ""),
    ("Calendar & Visits", "Visit Form Options", "/api/visit/options", ""),
    ("Calendar & Visits", "Visit Status Taxonomy", "/api/visit/status", ""),
    ("Calendar & Visits", "Visit Service Form Options", "/api/visit-service-form/options", ""),
    ("Calendar & Visits", "Visit Tags", "/api/tags/visit", ""),
    ("Calendar & Visits", "Running Timesheets", "/api/running-time-sheet", ""),

    # 7. FSM Operations & Reports
    ("FSM Operations & Reports", "List Field Technicians", "/api/engineer?current_page=1&per_page=5&team=0&entity=0&filter_date_type=appointment&status=all", ""),
    ("FSM Operations & Reports", "Get Technician Detail", "/api/engineer/{id}", "engineer"),
    ("FSM Operations & Reports", "Technician Simple List", "/api/engineer-list", ""),
    ("FSM Operations & Reports", "Technician Filter List", "/api/engineer-list-filter", ""),
    ("FSM Operations & Reports", "Technician Form Options", "/api/engineer/options", ""),
    ("FSM Operations & Reports", "Technician Settings", "/api/engineer/settings", ""),
    ("FSM Operations & Reports", "Technician Incident Reports", "/api/technician/incident", ""),
    ("FSM Operations & Reports", "List Drivers", "/api/driver-list", ""),
    ("FSM Operations & Reports", "List Teams", "/api/team", ""),
    ("FSM Operations & Reports", "Common Team Dictionary", "/api/common-team", ""),
    ("FSM Operations & Reports", "List Technician Leaves", "/api/leave", ""),
    ("FSM Operations & Reports", "Leave Types Catalog", "/api/leave-types", ""),
    ("FSM Operations & Reports", "Leave Form Options", "/api/leave/options", ""),
    ("FSM Operations & Reports", "Leave Status Taxonomy", "/api/leave/status", ""),
    ("FSM Operations & Reports", "List Projects", "/api/projects?status=all&per_page=5", ""),
    ("FSM Operations & Reports", "Get Project Detail", "/api/projects/{id}", "projects"),
    ("FSM Operations & Reports", "Get Project Files", "/api/project-file/{id}", "projects"),
    ("FSM Operations & Reports", "Project Weekly Graph", "/api/project/{id}/graph/this_week", "projects"),
    ("FSM Operations & Reports", "Project Global Graph", "/api/project-graph", ""),
    ("FSM Operations & Reports", "Project Team Members", "/api/project/members", ""),
    ("FSM Operations & Reports", "Project Status Taxonomy", "/api/project/status", ""),
    ("FSM Operations & Reports", "Project Milestone Status", "/api/project-milestone/status", ""),
    ("FSM Operations & Reports", "Project Costing List", "/api/project/costing", ""),
    ("FSM Operations & Reports", "Project Tasks List", "/api/tasks", ""),
    ("FSM Operations & Reports", "List Suppliers", "/api/supplier?status=all&per_page=5", ""),
    ("FSM Operations & Reports", "Get Supplier Detail", "/api/supplier/{id}", "supplier"),
    ("FSM Operations & Reports", "Supplier Dropdown List", "/api/supplier-list", ""),
    ("FSM Operations & Reports", "Supplier Group List", "/api/supplier/group-list", ""),
    ("FSM Operations & Reports", "Supplier Form Options", "/api/supplier/options", ""),
    ("FSM Operations & Reports", "Supplier Categories", "/api/categories/supplier", ""),
    ("FSM Operations & Reports", "List Preventive Maintenance", "/api/preventive-maintanance", ""),
    ("FSM Operations & Reports", "Preventive Maint Options", "/api/preventive-maintanance/options", ""),
    ("FSM Operations & Reports", "Delivery Status Taxonomy", "/api/delivery/status", ""),
    ("FSM Operations & Reports", "Delivery Counters", "/api/delivery/counts", ""),
    ("FSM Operations & Reports", "List Warranties", "/api/warranty", ""),
    ("FSM Operations & Reports", "Warranty Options", "/api/warranty/options", ""),
    ("FSM Operations & Reports", "List Bug Reports", "/api/bug?status=all&per_page=5", ""),
    ("FSM Operations & Reports", "List Error Codes", "/api/error-code?status=all&per_page=5", ""),
    ("FSM Operations & Reports", "Error Code Options", "/api/error-code/options", ""),
    ("FSM Operations & Reports", "Dashboard KPI Counts", "/api/dashboard-count", ""),
    ("FSM Operations & Reports", "Unified Listing Registry", "/api/listing/all", ""),
    ("FSM Operations & Reports", "Custom Reports List", "/api/report?status=all&per_page=5", ""),
    ("FSM Operations & Reports", "Global Tags List", "/api/tags", ""),
    ("FSM Operations & Reports", "Tags Lookup List", "/api/tags-list", ""),
    ("FSM Operations & Reports", "Zone Territory Search", "/api/zone-territory/search", ""),

    # 8. Info-Tech Integration
    ("Info-Tech Integration", "Info-Tech Gateway Status", "/api/infotech/status", ""),
    ("Info-Tech Integration", "Info-Tech OAuth URL", "/api/infotech/url", ""),
    ("Info-Tech Integration", "List All Sync Logs", "/api/infotech/logs?per_page=10", ""),
    ("Info-Tech Integration", "Get Sync Log Detail", "/api/infotech/logs/{id}", "infotech_log"),
    ("Info-Tech Integration", "Filter Logs: status=success", "/api/infotech/logs?status=success&per_page=10", ""),
    ("Info-Tech Integration", "Filter Logs: status=skipped", "/api/infotech/logs?status=skipped&per_page=10", ""),
    ("Info-Tech Integration", "Filter Logs: status=failed", "/api/infotech/logs?status=failed&per_page=10", ""),
]

# Deduplicate exact path templates while preserving order
_seen_paths = set()
ENDPOINT_MATRIX: List[Tuple[str, str, str, str]] = []
for row in _RAW_MATRIX:
    if row[2] not in _seen_paths and "disconnect" not in row[2].lower():
        _seen_paths.add(row[2])
        ENDPOINT_MATRIX.append(row)


@pytest.mark.parametrize(
    "category,name,path_tpl,id_key",
    ENDPOINT_MATRIX,
    ids=[f"{c}::{n}" for c, n, _, _ in ENDPOINT_MATRIX],
)
def test_api_returns_http_200(
    category: str,
    name: str,
    path_tpl: str,
    id_key: str,
    api_headers: dict,
    live_entity_ids: Dict[str, int],
):
    """Verifies endpoint returns HTTP 200 OK and parses as valid payload."""
    path = path_tpl.format(id=live_entity_ids[id_key]) if id_key else path_tpl
    url = f"{settings.BASE_URL}{path}"

    t0 = time.perf_counter()
    res = requests.get(url, headers=api_headers, timeout=20)
    latency_ms = round((time.perf_counter() - t0) * 1000, 1)

    is_json = False
    note = ""
    if not res.text.strip():
        is_json = True
        note = "HTTP 200 OK (Empty Health Ping Body)"
    else:
        try:
            payload = res.json()
            is_json = isinstance(payload, (dict, list))
            if isinstance(payload, dict):
                note = str(payload.get("message") or f"keys={len(payload)}")[:90]
            else:
                note = f"items={len(payload)}"
        except Exception as exc:
            note = f"Non-JSON response: {exc}"

    _API_AUDIT_RESULTS.append({
        "category": category,
        "name": name,
        "method": "GET",
        "path": path,
        "status_code": res.status_code,
        "latency_ms": latency_ms,
        "note": note,
    })

    assert res.status_code == 200, f"[{category}] GET {path} returned HTTP {res.status_code}: {res.text[:250]}"
    assert is_json, f"[{category}] GET {path} returned 200 but invalid JSON: {res.text[:200]}"
