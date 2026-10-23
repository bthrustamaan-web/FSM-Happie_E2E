"""
Unified Quotation Automation Runner
===================================
Runs all Quotation test cases (Full CRUD Lifecycle, Multi-Status Transitions,
Relational Conformance, and Audit Trail History) from a single unified entry point.

Usage:
    python run_quotation_tests.py            # Run complete Quotation CRUD & Multi-Status Lifecycle
"""

import sys
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest


def main():
    parser = argparse.ArgumentParser(description="Unified Quotation Module Test Runner")
    args = parser.parse_args()

    print("=" * 80)
    print("🚀 UNIFIED QUOTATION AUTOMATION TEST RUNNER")
    print("=" * 80)

    quot_test_dir = PROJECT_ROOT / "tests" / "quotation"
    test_targets = [str(quot_test_dir / "test_quotation_crud.py")]
    print("🎯 Target: Quotation Full CRUD, Multi-Status Lifecycle (DRAFT, SENT, ACCEPTED, REJECTED) & Audit Trail")

    pytest_args = test_targets + ["-v", "-s", "--tb=short"]
    exit_code = pytest.main(pytest_args)

    print("\n" + "=" * 80)
    if exit_code == 0:
        print("✅ ALL QUOTATION TESTS PASSED SUCCESSFULLY WITH 100% ACCURACY!")
        print("📊 Report available in 'reports/' directory:")
        print("   - reports/quotation_crud_report.html")
    else:
        print(f"❌ TEST SUITE FINISHED WITH EXIT CODE: {exit_code}")
    print("=" * 80)

    sys.exit(exit_code)


if __name__ == "__main__":
    main()

