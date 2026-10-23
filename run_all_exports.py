"""
All Export Tests Runner
=======================
Executes all end-to-end export automation tests across all modules at once:
1. CRM > Customer Export (Full 16-Column & Live Dataset Validation)
2. Sales > Quotation Export (Date filtering, Excel download, RAG/LLM validation)
3. Sales > Invoice Export (Excel download, schema & record validation)
4. Payment Export (Excel download, schema & record validation)

Usage:
    python run_all_exports.py
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest

EXPORT_TESTS = [
    str(PROJECT_ROOT / "tests" / "customer" / "test_customer_export.py"),
    str(PROJECT_ROOT / "tests" / "test_quotation_export.py"),
    str(PROJECT_ROOT / "tests" / "test_invoice_export.py"),
    str(PROJECT_ROOT / "tests" / "test_payment_export.py"),
]

def main():
    print("=" * 80)
    print("🚀 RUNNING ALL EXPORT MODULE TESTS AT ONCE")
    print("=" * 80)
    print("🎯 Target Modules:")
    print("   1. Customer Export  (tests/customer/test_customer_export.py)")
    print("   2. Quotation Export (tests/test_quotation_export.py)")
    print("   3. Invoice Export   (tests/test_invoice_export.py)")
    print("   4. Payment Export   (tests/test_payment_export.py)")
    print("-" * 80)

    pytest_args = EXPORT_TESTS + ["-v", "-s", "--tb=short"]
    exit_code = pytest.main(pytest_args)

    print("\n" + "=" * 80)
    if exit_code == 0:
        print("✅ ALL EXPORT TESTS PASSED SUCCESSFULLY!")
    else:
        print(f"⚠️ EXPORT TESTS FINISHED (Exit code: {exit_code})")

    print("\n📊 Generated Visual HTML Reports in 'reports/':")
    print("   - reports/customer_export_report.html")
    print("   - reports/quotation_export_report.html")
    print("   - reports/invoice_export_report.html")
    print("   - reports/payment_export_report.html")
    print("=" * 80)

    sys.exit(exit_code)

if __name__ == "__main__":
    main()

