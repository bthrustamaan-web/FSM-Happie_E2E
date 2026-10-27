"""
Unified Parts Automation Test Runner
====================================
Executes full CRUD and Lifecycle test suite for Parts module:
- TC01: Listing Table Readiness & Grid Column Integrity
- TC02: Negative Validation & Mandatory Field Enforcement
- TC03: Create Singapore Anchor Part (PART-XXXXX)
- TC04: Listing Search & Column Fidelity Assertion
- TC05: 360° Multi-Tab Detail View Inspection (OVERVIEW, SUPPLIER, ATTACHMENTS, HISTORY)
- TC06: Status Lifecycle - Deactivation (Mark as In-Active)
- TC07: Status Lifecycle - Reactivation (Mark as Active)
- TC08: Part Profile Mutation & Persistence (PUT /api/parts/<id>)
- TC09: Immutable History & Audit Trail Assertion
- TC10: Executive Visual HTML Report Synthesis & Verification

Usage:
    python run_part_tests.py
"""

import sys
import subprocess
from pathlib import Path


def main():
    print("=" * 80)
    print("📦 UNIFIED PARTS AUTOMATION TEST RUNNER")
    print("=" * 80)
    print("🎯 Target: Full CRUD, Validation Enforcement, 360° Multi-Tab, Status Lifecycle & Audit")

    test_path = "tests/part/test_part_crud.py"

    # Run pytest with plugin isolation and live console output
    cmd = [
        sys.executable,
        "-m", "pytest",
        test_path,
        "-p", "no:playwright",
        "-v",
        "-s",
        "--tb=short"
    ]

    result = subprocess.run(cmd)

    print("\n" + "=" * 80)
    if result.returncode == 0:
        print("✅ ALL PARTS CRUD TESTS PASSED SUCCESSFULLY WITH 100% ACCURACY!")
        print("📊 Executive Report available in 'reports/' directory:")
        print("   - reports/part_crud_report.html")
    else:
        print(f"❌ TEST SUITE FINISHED WITH EXIT CODE: {result.returncode}")
    print("=" * 80)

    return result.returncode


if __name__ == "__main__":
    sys.exit(main())

