with open('run_infotech_tests.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace run_suite definition
old_target = """def run_suite():
    print("=" * 80)
    print("Happie FSM ↔ Info-Tech Accounting Master Integration Runner (335 Scenarios)")
    print("=" * 80)
    
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    report_filename = f"infotech_integration_report_{timestamp}.html"
    
    # 1. Run pytest on all 4 enterprise test suites (417 Scenarios)
    test_paths = [
        "tests/infotech/test_infotech_integration.py",
        "tests/infotech/test_infotech_security_contracts.py",
        "tests/infotech/test_infotech_defect_reproduction.py",
        "tests/infotech/test_infotech_guide_workflows.py"
    ]
    print(f"\\n[Runner] Executing 417-Scenario Enterprise Master Suite across {len(test_paths)} test suites...\\n")
    
    args = [
        "-v",
        "-s",
        *test_paths,
        "--tb=short"
    ]
    
    exit_code = pytest.main(args)
    print(f"\\n[Runner] Pytest execution finished with exit code: {exit_code}")"""

new_replacement = """def run_suite(skip_pytest: bool = False):
    print("=" * 80)
    print("Happie FSM ↔ Info-Tech Accounting Master Integration Runner (335 Scenarios)")
    print("=" * 80)
    
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    report_filename = f"infotech_integration_report_{timestamp}.html"
    
    # 1. Run pytest on all 4 enterprise test suites (417 Scenarios)
    test_paths = [
        "tests/infotech/test_infotech_integration.py",
        "tests/infotech/test_infotech_security_contracts.py",
        "tests/infotech/test_infotech_defect_reproduction.py",
        "tests/infotech/test_infotech_guide_workflows.py"
    ]
    if not skip_pytest:
        print(f"\\n[Runner] Executing 417-Scenario Enterprise Master Suite across {len(test_paths)} test suites...\\n")
        args = [
            "-v",
            "-s",
            *test_paths,
            "--tb=short"
        ]
        exit_code = pytest.main(args)
        print(f"\\n[Runner] Pytest execution finished with exit code: {exit_code}")
    else:
        print("\\n[Runner] Skipping pytest execution (--report-only mode)...")"""

old_main = """if __name__ == "__main__":
    run_suite()"""

new_main = """if __name__ == "__main__":
    skip = "--report-only" in sys.argv
    run_suite(skip_pytest=skip)"""

# Fix line endings if needed
content_normalized = content.replace("\r\n", "\n")
old_target_normalized = old_target.replace("\r\n", "\n")
old_main_normalized = old_main.replace("\r\n", "\n")

if old_target_normalized in content_normalized:
    content_normalized = content_normalized.replace(old_target_normalized, new_replacement)
    content_normalized = content_normalized.replace(old_main_normalized, new_main)
    with open('run_infotech_tests.py', 'w', encoding='utf-8') as f:
        f.write(content_normalized)
    print("Successfully patched run_infotech_tests.py!")
else:
    print("Target block not found in content!")

