"""
Unified Technician CRUD & Lifecycle Automation Runner
=====================================================
Executes all 10 end-to-end scenarios covering Technician (Engineer) module:
- TC01: Listing Readiness & Column Integrity
- TC02: Negative Validation & Mandatory Field Enforcement
- TC03: Create Singapore Anchor Technician (ENG-XXXX)
- TC04: Listing Search & Relational Fidelity
- TC05: 360° Detail View Inspection
- TC06: Update Technician Profile & Emergency Contacts
- TC07: Status Lifecycle - Deactivation (MARK AS IN-ACTIVE)
- TC08: Status Lifecycle - Reactivation (MARK AS ACTIVE)
- TC09: Audit Trail & History Verification
- TC10: Report Generation & Executive Metric Synthesis

Usage:
    python run_technician_tests.py
"""

import sys
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest


def main():
    parser = argparse.ArgumentParser(description="Technician Module CRUD & Lifecycle Runner")
    args = parser.parse_args()

    print("=" * 80)
    print("🚀 UNIFIED TECHNICIAN AUTOMATION TEST RUNNER")
    print("=" * 80)
    print("🎯 Target: Full CRUD, Validation Enforcement, Status Lifecycle, and 360° Audit")

    test_file = PROJECT_ROOT / "tests" / "technician" / "test_technician_crud.py"
    pytest_args = [str(test_file), "-v", "-s", "--tb=short", "-p", "no:playwright"]
    exit_code = pytest.main(pytest_args)

    print("\n" + "=" * 80)
    if exit_code == 0:
        print("✅ ALL TECHNICIAN CRUD TESTS PASSED SUCCESSFULLY WITH 100% ACCURACY!")
        print("📊 Executive Report available in 'reports/' directory:")
        print("   - reports/technician_crud_report.html")
    else:
        print(f"❌ TEST SUITE FINISHED WITH EXIT CODE: {exit_code}")
    print("=" * 80)

    sys.exit(exit_code)


if __name__ == "__main__":
    main()
