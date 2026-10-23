"""
Unified Invoice Automation Runner
=================================
Runs all Invoice test cases (Full Creation from Quotation, Multi-Phase Payment
Lifecycle: PARTIALLY PAID -> PAID -> OVERPAYMENT, Credit Note & Inventory Return,
Customer 360° Relational Binding, and Audit Trail History) from a single entry point.

Usage:
    python run_invoice_tests.py            # Run complete Invoice Suite
"""

import sys
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest


def main():
    parser = argparse.ArgumentParser(description="Unified Invoice Module Test Runner")
    args = parser.parse_args()

    print("=" * 80)
    print("🚀 UNIFIED INVOICE AUTOMATION TEST RUNNER")
    print("=" * 80)

    inv_test_dir = PROJECT_ROOT / "tests" / "invoice"
    test_targets = [str(inv_test_dir / "test_invoice_crud.py")]
    print("🎯 Target: Invoice Creation, Multi-Phase Payments (PARTIAL, PAID, OVERPAYMENT), Credit Note & Customer 360°")

    pytest_args = test_targets + ["-v", "-s", "--tb=short"]
    exit_code = pytest.main(pytest_args)

    print("\n" + "=" * 80)
    if exit_code == 0:
        print("✅ ALL INVOICE TESTS PASSED SUCCESSFULLY WITH 100% ACCURACY!")
        print("📊 Report available in 'reports/' directory:")
        print("   - reports/invoice_crud_report.html")
    else:
        print(f"❌ TEST SUITE FINISHED WITH EXIT CODE: {exit_code}")
    print("=" * 80)

    sys.exit(exit_code)


if __name__ == "__main__":
    main()

