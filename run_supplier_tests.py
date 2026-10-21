"""
Unified Supplier Automation Runner
==================================
Runs all Supplier test cases (Full CRUD Lifecycle, Status Management, and Relational Dependencies)
from a single unified entry point.

Usage:
    python run_supplier_tests.py            # Run complete Supplier CRUD & Relational Lifecycle
"""

import sys
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest

def main():
    parser = argparse.ArgumentParser(description="Unified Supplier Module Test Runner")
    args = parser.parse_args()

    print("=" * 80)
    print("🚀 UNIFIED SUPPLIER AUTOMATION TEST RUNNER")
    print("=" * 80)

    supplier_test_dir = PROJECT_ROOT / "tests" / "supplier"
    test_targets = [str(supplier_test_dir / "test_supplier_crud.py")]
    print("🎯 Target: Supplier Full Lifecycle CRUD & Relational Integrity")

    pytest_args = test_targets + ["-v", "-s", "--tb=short"]
    exit_code = pytest.main(pytest_args)

    print("\n" + "=" * 80)
    if exit_code == 0:
        print("✅ ALL SUPPLIER TESTS PASSED SUCCESSFULLY WITH 100% ACCURACY!")
        print("📊 Report available in 'reports/' directory:")
        print("   - reports/supplier_crud_report.html")
    else:
        print(f"❌ TEST SUITE FINISHED WITH EXIT CODE: {exit_code}")
    print("=" * 80)

    sys.exit(exit_code)

if __name__ == "__main__":
    main()

