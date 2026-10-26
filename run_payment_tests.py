"""
Unified Payment Automation Runner
=================================
Runs all Payment verification test cases:
- Payment Table Structure & Column Headers
- Invoice Relational Payment Records Presence
- Multi-Phase Payment Modes & Amounts Verification (Partial, Full, Overpayment)
- Payment Barcode Search Filtering
- Payment Detail View Fidelity (Customer 360, Address, Contact)
- Source Invoice Hyperlink & Invoice Amount Binding
- Transaction ID & Audit Note Persistence
- Detail Navigation & Visual HTML Report Generation

Usage:
    python run_payment_tests.py
"""

import sys
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest


def main():
    parser = argparse.ArgumentParser(description="Unified Payment Module Verification Runner")
    args = parser.parse_args()

    print("=" * 80)
    print("🚀 UNIFIED PAYMENT AUTOMATION TEST RUNNER")
    print("=" * 80)
    print("🎯 Target: Payment Listing, Invoice Relational Binding, and Detail View Fidelity")

    payment_test = PROJECT_ROOT / "tests" / "payment" / "test_payment_verification.py"
    pytest_args = [str(payment_test), "-v", "-s", "--tb=short"]
    exit_code = pytest.main(pytest_args)

    print("\n" + "=" * 80)
    if exit_code == 0:
        print("✅ ALL PAYMENT VERIFICATION TESTS PASSED SUCCESSFULLY WITH 100% ACCURACY!")
        print("📊 Report available in 'reports/' directory:")
        print("   - reports/payment_verification_report.html")
    else:
        print(f"❌ TEST SUITE FINISHED WITH EXIT CODE: {exit_code}")
    print("=" * 80)

    sys.exit(exit_code)


if __name__ == "__main__":
    main()

