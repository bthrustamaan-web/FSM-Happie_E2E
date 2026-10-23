"""
Unified Sites (Property) Automation Runner
==========================================
Runs all Site Location test cases (Full CRUD Lifecycle, Relational Dependencies, and Audit Trail History)
from a single unified entry point.

Usage:
    python run_site_tests.py            # Run complete Sites CRUD & Relational Lifecycle
"""

import sys
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest


def main():
    parser = argparse.ArgumentParser(description="Unified Sites (Property) Module Test Runner")
    args = parser.parse_args()

    print("=" * 80)
    print("🚀 UNIFIED SITES (PROPERTY) AUTOMATION TEST RUNNER")
    print("=" * 80)

    site_test_dir = PROJECT_ROOT / "tests" / "site"
    test_targets = [str(site_test_dir / "test_site_crud.py")]
    print("🎯 Target: Sites Full Lifecycle CRUD, Multi-Site Relational Conformance & Audit Trail")

    pytest_args = test_targets + ["-v", "-s", "--tb=short"]
    exit_code = pytest.main(pytest_args)

    print("\n" + "=" * 80)
    if exit_code == 0:
        print("✅ ALL SITES (PROPERTY) TESTS PASSED SUCCESSFULLY WITH 100% ACCURACY!")
        print("📊 Report available in 'reports/' directory:")
        print("   - reports/site_crud_report.html")
    else:
        print(f"❌ TEST SUITE FINISHED WITH EXIT CODE: {exit_code}")
    print("=" * 80)

    sys.exit(exit_code)


if __name__ == "__main__":
    main()

