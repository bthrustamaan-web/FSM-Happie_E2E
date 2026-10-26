"""
Unified Technician Leave CRUD & Lifecycle Automation Runner
===========================================================
Executes all 10 end-to-end scenarios covering the Leave Module:
- TC01: Listing Table Readiness & Grid Column Integrity
- TC02: Negative Validation & Disabled Save Button Enforcement
- TC03: Create New Leave Application (LEV-XXXXXX) for Staff Member
- TC04: Listing Search & Column Fidelity Assertion
- TC05: 360° Leave Detail View & Multi-Tab Inspection
- TC06: Leave Analytics Widget & Balance Quota Verification
- TC07: Status Lifecycle Transition (MORE... -> MARK AS APPROVED)
- TC08: Query Filter Synchronization (?status=approved vs ?status=pending)
- TC09: Audit Trail & History Verification on Detail View
- TC10: Visual Executive HTML Report Generation with Embedded Screenshots

Usage:
    python run_leave_tests.py
"""

import sys
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest


def main():
    parser = argparse.ArgumentParser(description="Technician Leave Module CRUD & Lifecycle Runner")
    args = parser.parse_args()

    print("=" * 80)
    print("🏖️ UNIFIED TECHNICIAN LEAVE AUTOMATION TEST RUNNER")
    print("=" * 80)
    print("🎯 Target: Full CRUD, Validation Enforcement, Status Lifecycle, and Quota Analytics")

    test_file = PROJECT_ROOT / "tests" / "leave" / "test_leave_crud.py"
    pytest_args = [str(test_file), "-v", "-s", "--tb=short", "-p", "no:playwright"]
    exit_code = pytest.main(pytest_args)

    print("\n" + "=" * 80)
    if exit_code == 0:
        print("✅ ALL TECHNICIAN LEAVE CRUD TESTS PASSED SUCCESSFULLY WITH 100% ACCURACY!")
        print("📊 Executive Report available in 'reports/' directory:")
        print("   - reports/leave_crud_report.html")
    else:
        print(f"❌ TEST SUITE FINISHED WITH EXIT CODE: {exit_code}")
    print("=" * 80)

    sys.exit(exit_code)


if __name__ == "__main__":
    main()

