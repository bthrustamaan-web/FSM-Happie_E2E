"""
Unified Product CRUD & Lifecycle Automation Runner
==================================================
Executes all 10 end-to-end scenarios covering the Product Module:
- TC01: Listing Table Readiness & Grid Column Integrity
- TC02: Negative Validation & Mandatory Field Enforcement (7 Fields)
- TC03: Create Singapore Anchor Product (PRD-XXXX)
- TC04: Listing Search & Column Fidelity Assertion
- TC05: 360° Product Detail View & Sub-Tabs Navigation
- TC06: Pricing & Inventory Ledger Verification
- TC07: Profile Update & Product Mutation
- TC08: Status Lifecycle - Deactivation (MARK AS IN-ACTIVE)
- TC09: Status Lifecycle - Reactivation (MARK AS ACTIVE) & Audit Trail Verification
- TC10: Report Generation & Executive Metric Synthesis

Usage:
    python run_product_tests.py
"""

import sys
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest


def main():
    parser = argparse.ArgumentParser(description="Product Module CRUD & Lifecycle Runner")
    args = parser.parse_args()

    print("=" * 80)
    print("📦 UNIFIED PRODUCT AUTOMATION TEST RUNNER")
    print("=" * 80)
    print("🎯 Target: Full CRUD, Validation Enforcement, Status Lifecycle, Pricing & Inventory")

    test_file = PROJECT_ROOT / "tests" / "product" / "test_product_crud.py"
    pytest_args = [str(test_file), "-v", "-s", "--tb=short", "-p", "no:playwright"]
    exit_code = pytest.main(pytest_args)

    print("\n" + "=" * 80)
    if exit_code == 0:
        print("✅ ALL PRODUCT CRUD TESTS PASSED SUCCESSFULLY WITH 100% ACCURACY!")
        print("📊 Executive Report available in 'reports/' directory:")
        print("   - reports/product_crud_report.html")
    else:
        print(f"❌ TEST SUITE FINISHED WITH EXIT CODE: {exit_code}")
    print("=" * 80)

    sys.exit(exit_code)


if __name__ == "__main__":
    main()

