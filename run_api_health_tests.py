"""
Runner: Happie FSM Full-System API HTTP 200 Verification Suite
============================================================
Executes `tests/api/test_all_apis_200.py` across all read-only FSM & Info-Tech
endpoints (~182 APIs) and generates `reports/api_health_200_report.html`.
"""

import sys
import pytest


def main() -> int:
    print("=" * 80)
    print("Happie FSM — Full-System API HTTP 200 Verification Runner")
    print("=" * 80)
    exit_code = pytest.main([
        "-v",
        "tests/api/test_all_apis_200.py",
        "--tb=short",
    ])
    print("=" * 80)
    print(f"API Health Suite Finished (Exit Code: {exit_code})")
    print("=" * 80)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
