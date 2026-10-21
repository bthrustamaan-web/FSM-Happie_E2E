"""
Unified Customer Automation Runner
==================================
Runs all Customer test cases (Company & Individual CRUD, Relational Dependencies, and Export)
from a single unified entry point.

Usage:
    python run_customer_tests.py            # Run complete Company & Individual CRUD lifecycle
    python run_customer_tests.py --export   # Run Customer export & 16-column dataset validation
    python run_customer_tests.py --all      # Run both CRUD suite and Export validation
"""

import sys
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest

def main():
    parser = argparse.ArgumentParser(description="Unified Customer Module Test Runner")
    parser.add_argument("--export", action="store_true", help="Run Customer Export validation only")
    parser.add_argument("--all", action="store_true", help="Run both Customer CRUD and Export tests")
    args = parser.parse_args()

    print("=" * 80)
    print("🚀 UNIFIED CUSTOMER AUTOMATION TEST RUNNER")
    print("=" * 80)

    customer_test_dir = PROJECT_ROOT / "tests" / "customer"

    if args.export:
        test_targets = [str(customer_test_dir / "test_customer_export.py")]
        print("🎯 Target: Customer Export & 16-Column Full Dataset Validation")
    elif args.all:
        test_targets = [
            str(customer_test_dir / "test_customer_crud.py"),
            str(customer_test_dir / "test_customer_export.py")
        ]
        print("🎯 Target: All Customer Tests (CRUD Lifecycle + Export Validation)")
    else:
        test_targets = [str(customer_test_dir / "test_customer_crud.py")]
        print("🎯 Target: Customer Full Lifecycle CRUD (Company & Individual)")

    pytest_args = test_targets + ["-v", "-s", "--tb=short"]
    exit_code = pytest.main(pytest_args)

    print("\n" + "=" * 80)
    if exit_code == 0:
        print("✅ ALL CUSTOMER TESTS PASSED SUCCESSFULLY WITH 100% ACCURACY!")
        print("📊 Reports available in 'reports/' directory:")
        print("   - reports/customer_crud_report.html")
        print("   - reports/customer_export_report.html")
    else:
        print(f"❌ TEST SUITE FINISHED WITH EXIT CODE: {exit_code}")
    print("=" * 80)

    sys.exit(exit_code)

if __name__ == "__main__":
    main()

