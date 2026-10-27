"""
Unified Customer Asset Automation Test Runner
=============================================
Executes full CRUD and Lifecycle test suite for Customer Asset module:
- TC01: Listing Table Readiness & Grid Column Integrity
- TC02: Negative Validation & Mandatory Field Enforcement (Customer, Property, Entity, Name, Serial No.)
- TC03: Create Singapore Anchor Customer Asset (CEQP-XXXX)
- TC04: Listing Search & Column Fidelity Assertion
- TC05: 360° Detail View Inspection & Multi-Tab Navigation (DETAILS, VISITS, WARRANTIES, ATTACHMENT, HISTORY)
- TC06: Customer Detail Profile Relational Reflection ('CUSTOMER ASSET' Tab)
- TC07: Status Lifecycle - Deactivation (MARK AS IN-ACTIVE)
- TC08: Status Lifecycle - Reactivation (MARK AS ACTIVE)
- TC09: Profile Update & Equipment Mutation
- TC10: Audit Trail & History Verification
- TC11: Report Generation & Executive Metric Synthesis

Usage:
    python run_customer_asset_tests.py
"""

import sys
import subprocess
from pathlib import Path

def main():
    print("=" * 80)
    print("📦 UNIFIED CUSTOMER ASSET AUTOMATION TEST RUNNER")
    print("=" * 80)
    print("🎯 Target: Full CRUD, Validation Enforcement, 360° Multi-Tab, Status Lifecycle & Audit")
    
    test_path = "tests/customer_asset/test_customer_asset_crud.py"
    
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
        print("✅ ALL CUSTOMER ASSET CRUD TESTS PASSED SUCCESSFULLY WITH 100% ACCURACY!")
        print("📊 Executive Report available in 'reports/' directory:")
        print("   - reports/customer_asset_crud_report.html")
    else:
        print(f"❌ TEST SUITE FINISHED WITH EXIT CODE: {result.returncode}")
    print("=" * 80)
    
    return result.returncode

if __name__ == "__main__":
    sys.exit(main())

