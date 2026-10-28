"""
Unified Master Export Automation Runner
=======================================
Executes all end-to-end export automation test suites across the Happie FSM platform:
 1. CRM > Customer Export     (tests/customer/test_customer_export.py)
 2. Sales > Quotation Export  (tests/test_quotation_export.py)
 3. Sales > Invoice Export    (tests/test_invoice_export.py)
 4. Payment Export            (tests/test_payment_export.py)
 5. [Optional] Info-Tech Sync (tests/infotech/test_infotech_integration.py)

Usage:
    python run_all_exports.py                       # Run all 4 Export suites
    python run_all_exports.py --include-infotech    # Run all 4 Export suites + Info-Tech Accounting Sync
    python run_all_exports.py --module customer     # Run specific export module
    python run_all_exports.py --module invoice,payment # Run comma-separated export modules
    python run_all_exports.py --list                # List all available export modules
    python run_all_exports.py --collect-only        # Dry-run / inspect collected tests
    python run_all_exports.py -x                    # Stop on first test failure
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

EXPORT_MODULES: Dict[str, Dict[str, Any]] = {
    "customer": {
        "name": "Customer Export",
        "description": "Full 16-Column schema validation, Excel download, RAG/LLM dataset integrity",
        "file": str(PROJECT_ROOT / "tests" / "customer" / "test_customer_export.py"),
        "report": "reports/customer_export_report.html",
        "category": "FSM Data Export"
    },
    "quotation": {
        "name": "Quotation Export",
        "description": "Date range filtering, dynamic Excel export, status taxonomy & tax assertion",
        "file": str(PROJECT_ROOT / "tests" / "test_quotation_export.py"),
        "report": "reports/quotation_export_report.html",
        "category": "FSM Data Export"
    },
    "invoice": {
        "name": "Invoice Export",
        "description": "Full sales invoice spreadsheet download, multi-line total consistency check",
        "file": str(PROJECT_ROOT / "tests" / "test_invoice_export.py"),
        "report": "reports/invoice_export_report.html",
        "category": "FSM Data Export"
    },
    "payment": {
        "name": "Payment Export",
        "description": "Payment transactions export, receipt matching, reconciliation spreadsheet check",
        "file": str(PROJECT_ROOT / "tests" / "test_payment_export.py"),
        "report": "reports/payment_export_report.html",
        "category": "FSM Data Export"
    },
    "infotech": {
        "name": "Info-Tech Accounting Export",
        "description": "One-Way Accounting Integration Gateway: Customer, Item, Invoice & Payment push",
        "file": str(PROJECT_ROOT / "tests" / "infotech" / "test_infotech_security_contracts.py"),
        "report": "reports/infotech_master_report_latest.html",
        "category": "Accounting Export Gateway"
    }
}


def print_banner():
    print("=" * 84)
    print(" 🚀 HAPPIE FSM UNIFIED EXPORT AUTOMATION TEST RUNNER")
    print("=" * 84)


def list_modules():
    print_banner()
    print("Available Export Test Modules:\n")
    print(f" {'#':<3} {'KEY':<14} {'MODULE NAME':<28} {'CATEGORY':<24} {'REPORT FILE'}")
    print("-" * 84)
    for idx, (key, info) in enumerate(EXPORT_MODULES.items(), 1):
        print(f" {idx:<3} {key:<14} {info['name']:<28} {info['category']:<24} {info['report']}")
    print("-" * 84)
    print("Run all standard exports:       python run_all_exports.py")
    print("Run with Info-Tech Accounting:  python run_all_exports.py --include-infotech")
    print("Run single export module:       python run_all_exports.py --module customer")
    print("=" * 84)


def main():
    parser = argparse.ArgumentParser(
        description="Unified Happie FSM Export Automation Runner",
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument(
        "--module", "-m",
        type=str,
        default="all",
        help="Target export module(s) separated by commas (e.g. customer, quotation, invoice, payment, all). Default: all"
    )
    parser.add_argument(
        "--include-infotech",
        action="store_true",
        help="Include Info-Tech Cloud Accounting export & security contract suite"
    )
    parser.add_argument(
        "--list", "-l",
        action="store_true",
        help="List all available export modules and exit"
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
    parser.add_argument(
        "--open", "-o",
        action="store_true",
        help="Automatically open the Master All-Exports HTML report in your default browser"
    )
    args = parser.parse_args()

    if args.list:
        list_modules()
        sys.exit(0)

    print_banner()

    # Determine selected modules (by default, standard 4 FSM export modules)
    standard_keys = ["customer", "quotation", "invoice", "payment"]
    if args.include_infotech:
        standard_keys.append("infotech")

    if args.module.lower() == "all":
        selected_keys = standard_keys
    else:
        raw_keys = [k.strip().lower() for k in args.module.split(",")]
        selected_keys = []
        for k in raw_keys:
            if k in EXPORT_MODULES:
                selected_keys.append(k)
            else:
                print(f"⚠️ Warning: Module '{k}' not found. Valid choices: {', '.join(EXPORT_MODULES.keys())}")
        if not selected_keys:
            print("❌ No valid modules selected. Use --list to see available options.")
            sys.exit(1)

    print(f"🎯 Selected Export Modules ({len(selected_keys)} suites):")
    target_files = []
    for k in selected_keys:
        info = EXPORT_MODULES[k]
        print(f"   • {info['name']:<30} -> {info['file']}")
        target_files.append(info["file"])

    print("-" * 84)
    print("⚡ Launching Pytest Runner across export test suites...")
    print("-" * 84)

    pytest_args = target_files + ["-v", "-s", "--tb=short"]
    if args.collect_only:
        pytest_args.append("--collect-only")
    if args.stop_on_fail:
        pytest_args.append("-x")
    if args.k:
        pytest_args.extend(["-k", args.k])

    start_time = time.time()
    exit_code = pytest.main(pytest_args)
    duration = time.time() - start_time

    # Generate Consolidated Master All-Exports Report
    master_report_path = None
    try:
        from services.master_export_reporter import generate_master_export_dashboard
        master_report_path = generate_master_export_dashboard()
    except Exception as e:
        print(f"⚠️ Notice: Could not generate master export report: {e}")

    print("\n" + "=" * 84)
    if exit_code == 0:
        print(f"✅ ALL EXPORT TESTS COMPLETED SUCCESSFULLY IN {duration:.2f}s!")
    else:
        print(f"⚠️ EXPORT TEST SUITE FINISHED (Exit code: {exit_code}) in {duration:.2f}s")

    if master_report_path and master_report_path.exists():
        print("=" * 84)
        print(" 🌟 MASTER ALL-EXPORTS CONSOLIDATED REPORT (ALL 4 SUITES IN 1 DASHBOARD):")
        print(f" 👉 {master_report_path.resolve().as_uri()}")
        print("=" * 84)

    print("\n📊 Individual Module Reports in 'reports/':")
    for k in selected_keys:
        rep = EXPORT_MODULES[k]["report"]
        rep_path = PROJECT_ROOT / rep
        status_marker = "📄 Available" if rep_path.exists() else "⌛ Scheduled"
        print(f"   - {rep:<36} [{status_marker}]")

    print("=" * 84)

    if args.open and master_report_path and master_report_path.exists():
        import webbrowser
        print(f"🚀 Opening Master All-Exports Dashboard in browser...")
        webbrowser.open(master_report_path.resolve().as_uri())

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
