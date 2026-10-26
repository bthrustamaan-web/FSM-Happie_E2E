"""
Unified Own Asset Automation Test Runner
========================================
Executes full CRUD and Lifecycle test suite for Own Asset module:
- TC01: Listing Table Readiness & Grid Column Integrity
- TC02: Negative Validation & Mandatory Field Enforcement (Name, Serial No.)
- TC03: Create Singapore Anchor Own Asset (AEQP-XXXX)
- TC04: Listing Search & Column Fidelity Assertion
- TC05: 360° Detail View Inspection & Multi-Tab Navigation (DETAILS, ATTACHMENT, WARRANTY, HISTORY)
- TC06: Status Lifecycle - Deactivation (MARK AS IN-ACTIVE)
- TC07: Status Lifecycle - Reactivation (MARK AS ACTIVE)
- TC08: Profile Update & Equipment Mutation
- TC09: Audit Trail & History Verification
- TC10: Report Generation & Executive Metric Synthesis

Usage:
    python run_asset_tests.py
"""

import sys
import subprocess
from pathlib import Path

def main():
    print("=" * 80)
    print("📦 UNIFIED OWN ASSET AUTOMATION TEST RUNNER")
    print("=" * 80)
    print("🎯 Target: Full CRUD, Validation Enforcement, 360° Multi-Tab, Status Lifecycle & Audit")
    
    test_path = "tests/asset/test_asset_crud.py"
    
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
        print("✅ ALL OWN ASSET CRUD TESTS PASSED SUCCESSFULLY WITH 100% ACCURACY!")
        print("📊 Executive Report available in 'reports/' directory:")
        print("   - reports/asset_crud_report.html")
    else:
        print(f"❌ TEST SUITE FINISHED WITH EXIT CODE: {result.returncode}")
    print("=" * 80)
    
    return result.returncode

if __name__ == "__main__":
    sys.exit(main())

