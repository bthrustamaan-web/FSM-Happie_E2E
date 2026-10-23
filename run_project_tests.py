"""
Unified Project Automation Runner
=================================
Runs all Project test cases (Anchor Customer Verification, Modal Creation Chain,
Full Creation with Pricing & Budget, Detail Overview Fidelity, Particulars Update,
Multi-Phase Status Transitions: Not Started -> In Progress -> On Hold -> Finished,
Audit Trail History Verification, and Standalone Visual HTML Report) from a single entry point.

Usage:
    python run_project_tests.py            # Run complete Project Suite
"""

import sys
import argparse
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest


def main():
    parser = argparse.ArgumentParser(description="Unified Project Module Test Runner")
    args = parser.parse_args()

    print("=" * 80)
    print("🚀 UNIFIED PROJECT AUTOMATION TEST RUNNER")
    print("=" * 80)

    project_test_dir = PROJECT_ROOT / "tests" / "project"
    test_targets = [str(project_test_dir / "test_project_crud.py")]
    print("🎯 Target: Project Full CRUD, Status Lifecycle (Not Started -> In Progress -> On Hold -> Finished), and Audit Trail")

    pytest_args = test_targets + ["-v", "-s", "--tb=short"]
    exit_code = pytest.main(pytest_args)

    print("\n" + "=" * 80)
    if exit_code == 0:
        print("✅ ALL PROJECT TESTS PASSED SUCCESSFULLY WITH 100% ACCURACY!")
        print("📊 Report available in 'reports/' directory:")
        print("   - reports/project_crud_report.html")
    else:
        print(f"❌ TEST SUITE FINISHED WITH EXIT CODE: {exit_code}")
    print("=" * 80)

    sys.exit(exit_code)


if __name__ == "__main__":
    main()

