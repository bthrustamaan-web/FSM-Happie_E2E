"""
Runner: Generate & Launch Master Enterprise Report
===================================================
Consolidates CRUD, Export, Info-Tech, Calculation, and Security into a unified report.
Usage:
  python run_master_report.py
  python run_master_report.py --open
"""

import sys
import shutil
import webbrowser
from pathlib import Path
from services.master_enterprise_reporter import MasterEnterpriseReporter
from services.video_reporter import VideoReporter

def main():
    reports_dir = Path("reports")
    VideoReporter(reports_dir).generate_video_report("video_proof_report.html")
    reporter = MasterEnterpriseReporter(reports_dir)
    report_file = reporter.generate_master_report("master_enterprise_report.html")

    # Also save standard copy as master_report.html
    master_copy = reports_dir / "master_report.html"
    shutil.copy(report_file, master_copy)
    print(f"[Master Runner] Copied to: {master_copy}")

    # Copy to brain dir
    brain_dir = Path(r"C:\Users\BT-Amaan\.gemini\antigravity\brain\65186212-4426-4425-834a-c6c644311743")
    if brain_dir.exists():
        try:
            shutil.copy(report_file, brain_dir / "master_enterprise_report.html")
            print(f"[Master Runner] Copied to brain directory: {brain_dir / 'master_enterprise_report.html'}")
        except Exception:
            pass

    print("\n" + "=" * 80)
    print("✅ ENTERPRISE MASTER REPORT GENERATED SUCCESSFULLY!")
    print(f"📁 Master Report File: {report_file.resolve()}")
    print("=" * 80 + "\n")

    if "--open" in sys.argv:
        print(f"🚀 Opening {report_file.name} in browser...")
        webbrowser.open(report_file.resolve().as_uri())

if __name__ == "__main__":
    main()

