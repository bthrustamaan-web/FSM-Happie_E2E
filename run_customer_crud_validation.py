"""
Customer Full Scenario Validation Runner
========================================
CLI executable to run the end-to-end Customer CRUD and Relational Dependency test suite:
- CREATE (Company vs. Individual, Validations)
- READ (Search, Status Filters, 360° Detail View Tabs)
- UPDATE (Particulars Modal, Persistence)
- STATUS LIFECYCLE (Deactivation & Reactivation via Bulk Action)
- RELATIONAL DEPENDENCIES (Quotations, Invoices, Property Address Cascading, Audit Trail)

Usage:
    python run_customer_crud_validation.py
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest

def main():
    print("=" * 80)
    print("🚀 STARTING CUSTOMER FULL CRUD & RELATIONAL DEPENDENCY TEST SUITE (100% ACCURACY)")
    print("=" * 80)

    test_file = PROJECT_ROOT / "tests" / "test_customer_full_scenarios.py"

    pytest_args = [
        str(test_file),
        "-v",
        "-s",
        "--tb=short"
    ]

    exit_code = pytest.main(pytest_args)
    print("\n" + "=" * 80)
    if exit_code == 0:
        print("✅ ALL CUSTOMER CRUD & RELATIONAL DEPENDENCY SCENARIOS PASSED WITH 100% ACCURACY!")
        print("📊 Visual Report Generated: reports/customer_crud_report.html")
    else:
        print(f"❌ TEST SUITE FINISHED WITH EXIT CODE: {exit_code}")
    print("=" * 80)

    sys.exit(exit_code)

if __name__ == "__main__":
    main()

