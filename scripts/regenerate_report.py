import sys
import os
sys.path.insert(0, os.path.abspath("."))
import shutil
from pathlib import Path
from services.infotech_reporter import InfoTechReporter
from services.infotech_rag_evaluator import InfotechRAGEvaluator
from config.settings import REPORTS_DIR

# Import scenarios, defects, and evidence from run_infotech_tests
# We can extract the data structures directly by loading the module without running run_suite
import run_infotech_tests

def build_report():
    print("Building fresh master report with updated live screenshots...")
    # Read run_infotech_tests.py to extract synced_evidence, defects, and scenarios
    # Or simply run the function that builds them
    
    # We can inspect run_infotech_tests
    # Let's extract synced_evidence, defects, scenarios using an execution block
    ss_dir = Path("screenshots/infotech")
    
    # Run the report generator block
    with open("run_infotech_tests.py", "r", encoding="utf-8") as f:
        code = f.read()
        
    # Find start of synced_evidence
    start_ev = code.find("synced_evidence = [")
    end_run = code.find("reporter = InfoTechReporter")
    
    # Prepare execution environment
    local_env = {
        "ss_dir": ss_dir,
        "Path": Path,
        "InfotechRAGEvaluator": InfotechRAGEvaluator,
        "InfoTechReporter": InfoTechReporter,
        "REPORTS_DIR": REPORTS_DIR,
        "shutil": shutil
    }
    
    # Execute definitions of synced_evidence, defects, scenarios
    data_code = code[start_ev:end_run]
    exec(data_code, local_env)
    
    synced_evidence = local_env["synced_evidence"]
    defects = local_env["defects"]
    scenarios = local_env["scenarios"]
    
    print(f"Loaded {len(synced_evidence)} evidence cards, {len(defects)} defects, {len(scenarios)} scenarios.")
    
    reporter = InfoTechReporter(output_dir=str(REPORTS_DIR))
    report_path = reporter.generate_html_report(
        summary={},
        scenarios=scenarios,
        defects=defects,
        synced_evidence=synced_evidence,
        filename="infotech_master_report_latest.html"
    )
    
    # Copy to latest and brain directory
    brain_latest = Path("C:/Users/BT-Amaan/.gemini/antigravity/brain/65186212-4426-4425-834a-c6c644311743") / "infotech_master_report_latest.html"
    shutil.copy(report_path, brain_latest)
    
    print("Master HTML Report generated successfully!")
    print(f"Path: {report_path}")
    print(f"Brain Copy: {brain_latest}")

if __name__ == "__main__":
    build_report()
