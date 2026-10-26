"""
Unified Multi-Status Payment Verification Runner
================================================
Runs all Multi-Status Payment verification scenarios:
- TC01: Payment Table Column Readiness
- TC02: PARTIALLY PAID status payment visibility ($96.00 Cash)
- TC03: PAID (Settlement) status payment visibility ($144.00 Bank Transfer)
- TC04: OVERPAYMENT status payment visibility ($50.00 Surplus)
- TC05: Partial Payment Detail Page Fidelity
- TC06: Full Settlement Detail Page Fidelity
- TC07: Overpayment Detail Page Fidelity
- TC08: Multi-Status Payment Reconciliation ($290.00 total)
- TC09: Standalone Visual HTML Report Generation

Usage:
    python run_payment_multi_status_tests.py
"""

import sys
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest


def main():
    parser = argparse.ArgumentParser(description="Multi-Status Payment Verification Runner")
    args = parser.parse_args()

    print("=" * 80)
    print("🚀 UNIFIED MULTI-STATUS PAYMENT AUTOMATION TEST RUNNER")
    print("=" * 80)
    print("🎯 Target: Cross-Module Visibility of PARTIALLY PAID, PAID, and OVERPAYMENT in Payment Section")

    test_file = PROJECT_ROOT / "tests" / "payment" / "test_payment_multi_status_visibility.py"
    pytest_args = [str(test_file), "-v", "-s", "--tb=short"]
    exit_code = pytest.main(pytest_args)

    print("\n" + "=" * 80)
    if exit_code == 0:
        print("✅ ALL MULTI-STATUS PAYMENT TESTS PASSED SUCCESSFULLY WITH 100% ACCURACY!")
        print("📊 Report available in 'reports/' directory:")
        print("   - reports/payment_multi_status_report.html")
    else:
        print(f"❌ TEST SUITE FINISHED WITH EXIT CODE: {exit_code}")
    print("=" * 80)

    sys.exit(exit_code)


if __name__ == "__main__":
    main()

