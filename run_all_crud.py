"""
Unified Master CRUD Automation Runner
=====================================
Executes all 13 end-to-end CRUD & Relational Lifecycle test suites across the Happie FSM platform:
 1. Customer Module        (tests/customer/test_customer_crud.py)
 2. Product Module         (tests/product/test_product_crud.py)
 3. Service Module         (tests/service/test_service_crud.py)
 4. Part Module            (tests/part/test_part_crud.py)
 5. Quotation Module       (tests/quotation/test_quotation_crud.py)
 6. Invoice Module         (tests/invoice/test_invoice_crud.py)
 7. Technician Module      (tests/technician/test_technician_crud.py)
 8. Asset Module           (tests/asset/test_asset_crud.py)
 9. Customer Asset Module  (tests/customer_asset/test_customer_asset_crud.py)
10. Leave Module           (tests/leave/test_leave_crud.py)
11. Project Module         (tests/project/test_project_crud.py)
12. Site Module            (tests/site/test_site_crud.py)
13. Supplier Module        (tests/supplier/test_supplier_crud.py)

Usage:
    python run_all_crud.py                       # Run all 13 CRUD suites (137 scenarios)
    python run_all_crud.py --module customer     # Run specific module
    python run_all_crud.py --module product,part # Run comma-separated modules
    python run_all_crud.py --list                # List all available modules
    python run_all_crud.py --collect-only        # Dry-run / inspect collected tests
    python run_all_crud.py -x                    # Stop on first test failure
"""

import sys
import time
import argparse
from pathlib import Path
from typing import Dict, Any, List

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest

CRUD_MODULES: Dict[str, Dict[str, str]] = {
    "customer": {
        "name": "Customer Module",
        "description": "Company & Individual CRUD, Singapore UEN/Postal, Relational cascading & Audit Trail",
        "file": str(PROJECT_ROOT / "tests" / "customer" / "test_customer_crud.py"),
        "report": "reports/customer_crud_report.html",
        "tests": "13 scenarios"
    },
    "product": {
        "name": "Product Module",
        "description": "Singapore Anchor Product, Pricing, Inventory Ledgers, Status Lifecycle & Sub-tabs",
        "file": str(PROJECT_ROOT / "tests" / "product" / "test_product_crud.py"),
        "report": "reports/product_crud_report.html",
        "tests": "10 scenarios"
    },
    "service": {
        "name": "Service Module",
        "description": "Service Catalog, Base Rates, Singapore Tax Handling & Lifecycle Management",
        "file": str(PROJECT_ROOT / "tests" / "service" / "test_service_crud.py"),
        "report": "reports/service_crud_report.html",
        "tests": "10 scenarios"
    },
    "part": {
        "name": "Part Module",
        "description": "Spare Parts Catalog, Cost/Sell Pricing, Inventory Tracking & Inactivation",
        "file": str(PROJECT_ROOT / "tests" / "part" / "test_part_crud.py"),
        "report": "reports/part_crud_report.html",
        "tests": "10 scenarios"
    },
    "quotation": {
        "name": "Quotation Module",
        "description": "Full Workflow: Draft -> Sent -> Accepted -> Invoicing Unlock & Relational Binding",
        "file": str(PROJECT_ROOT / "tests" / "quotation" / "test_quotation_crud.py"),
        "report": "reports/quotation_crud_report.html",
        "tests": "10 scenarios"
    },
    "invoice": {
        "name": "Invoice Module",
        "description": "Complete Lifecycle: Partial Payment, Full Payment, Overpayment, Credit Note & Ag-Grid",
        "file": str(PROJECT_ROOT / "tests" / "invoice" / "test_invoice_crud.py"),
        "report": "reports/invoice_crud_report.html",
        "tests": "10 scenarios"
    },
    "technician": {
        "name": "Technician Module",
        "description": "Field Personnel CRUD, Skills, Contact Data, Status Deactivation & Reactivation",
        "file": str(PROJECT_ROOT / "tests" / "technician" / "test_technician_crud.py"),
        "report": "reports/technician_crud_report.html",
        "tests": "10 scenarios"
    },
    "asset": {
        "name": "Asset Module",
        "description": "Company Equipment Registry, Serial/Barcode Tracking, Relational Service History",
        "file": str(PROJECT_ROOT / "tests" / "asset" / "test_asset_crud.py"),
        "report": "reports/asset_crud_report.html",
        "tests": "10 scenarios"
    },
    "customer_asset": {
        "name": "Customer Asset Module",
        "description": "Customer Site Equipment, Warranty Dates, Installed Base Relational Mapping",
        "file": str(PROJECT_ROOT / "tests" / "customer_asset" / "test_customer_asset_crud.py"),
        "report": "reports/customer_asset_crud_report.html",
        "tests": "11 scenarios"
    },
    "leave": {
        "name": "Leave Module",
        "description": "Staff Leave Applications, Quota Balance Verification, Multi-Day Workflows & Approval",
        "file": str(PROJECT_ROOT / "tests" / "leave" / "test_leave_crud.py"),
        "report": "reports/leave_crud_report.html",
        "tests": "10 scenarios"
    },
    "project": {
        "name": "Project Module",
        "description": "Commercial Contracts, Milestone Progression, Stages, Customer Linking & Audit",
        "file": str(PROJECT_ROOT / "tests" / "project" / "test_project_crud.py"),
        "report": "reports/project_crud_report.html",
        "tests": "10 scenarios"
    },
    "site": {
        "name": "Site Module",
        "description": "Customer Branch/Facility Locations, Multi-Site Management & Visit Logs",
        "file": str(PROJECT_ROOT / "tests" / "site" / "test_site_crud.py"),
        "report": "reports/site_crud_report.html",
        "tests": "10 scenarios"
    },
    "supplier": {
        "name": "Supplier Module",
        "description": "Vendor Profiles, Singapore Postal/Tax IDs, Product Line Relational Cascading",
        "file": str(PROJECT_ROOT / "tests" / "supplier" / "test_supplier_crud.py"),
        "report": "reports/supplier_crud_report.html",
        "tests": "13 scenarios"
    },
}


def print_banner():
    print("=" * 84)
    print(" 🚀 HAPPIE FSM UNIFIED CRUD AUTOMATION TEST RUNNER (13 MODULES / 137 SCENARIOS)")
    print("=" * 84)


def list_modules():
    print_banner()
    print("Available CRUD Modules for Execution:\n")
    print(f" {'#':<3} {'KEY':<16} {'MODULE NAME':<24} {'TESTS':<14} {'REPORT FILE'}")
    print("-" * 84)
    for idx, (key, info) in enumerate(CRUD_MODULES.items(), 1):
        print(f" {idx:<3} {key:<16} {info['name']:<24} {info['tests']:<14} {info['report']}")
    print("-" * 84)
    print("Run all modules:       python run_all_crud.py")
    print("Run single module:     python run_all_crud.py --module customer")
    print("Run multiple modules:   python run_all_crud.py --module product,invoice,part")
    print("=" * 84)


def main():
    parser = argparse.ArgumentParser(
        description="Unified Happie FSM CRUD Automation Runner",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument(
        "--module", "-m",
        type=str,
        default="all",
        help="Target CRUD module(s) separated by commas (e.g. customer, product, all). Default: all"
    )
    parser.add_argument(
        "--list", "-l",
        action="store_true",
        help="List all available CRUD test modules and exit"
    )
    parser.add_argument(
        "--collect-only",
        action="store_true",
        help="Perform dry-run discovery of tests without executing browser interactions"
    )
    parser.add_argument(
        "-x", "--stop-on-fail",
        action="store_true",
        help="Halt test suite immediately upon encountering the first failure"
    )
    parser.add_argument(
        "-k",
        type=str,
        default="",
        help="Only run tests matching the given substring expression"
    )
    args = parser.parse_args()

    if args.list:
        list_modules()
        sys.exit(0)

    print_banner()

    # Determine selected modules
    if args.module.lower() == "all":
        selected_keys = list(CRUD_MODULES.keys())
    else:
        raw_keys = [k.strip().lower() for k in args.module.split(",")]
        selected_keys = []
        for k in raw_keys:
            if k in CRUD_MODULES:
                selected_keys.append(k)
            else:
                print(f"⚠️ Warning: Module '{k}' not found. Valid choices: {', '.join(CRUD_MODULES.keys())}")
        if not selected_keys:
            print("❌ No valid modules selected. Use --list to see available options.")
            sys.exit(1)

    print(f"🎯 Selected Modules ({len(selected_keys)} of 13):")
    target_files = []
    for k in selected_keys:
        info = CRUD_MODULES[k]
        print(f"   • {info['name']:<24} [{info['tests']}] -> {info['file']}")
        target_files.append(info["file"])

    print("-" * 84)
    print("⚡ Launching Pytest Runner across selected CRUD suites...")
    print("-" * 84)

    pytest_args = target_files + ["-v", "-s", "--tb=short", "-p", "no:playwright"]
    if args.collect_only:
        pytest_args.append("--collect-only")
    if args.stop_on_fail:
        pytest_args.append("-x")
    if args.k:
        pytest_args.extend(["-k", args.k])

    start_time = time.time()
    exit_code = pytest.main(pytest_args)
    duration = time.time() - start_time

    print("\n" + "=" * 84)
    if exit_code == 0:
        print(f"✅ ALL CRUD TESTS COMPLETED SUCCESSFULLY IN {duration:.2f}s!")
    else:
        print(f"⚠️ CRUD TEST SUITE FINISHED (Exit code: {exit_code}) in {duration:.2f}s")

    print("\n📊 Generated Executive Visual Reports in 'reports/':")
    for k in selected_keys:
        rep = CRUD_MODULES[k]["report"]
        rep_path = PROJECT_ROOT / rep
        status_marker = "📄 Available" if rep_path.exists() else "⌛ Scheduled"
        print(f"   - {rep:<36} [{status_marker}]")

    print("=" * 84)
    sys.exit(exit_code)


if __name__ == "__main__":
    main()

