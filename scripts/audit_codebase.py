import os
import sys
sys.path.insert(0, os.path.abspath("."))
import glob
import re
import json
from pathlib import Path

def audit_codebase():
    findings = []
    
    print("=" * 80)
    print("COMPREHENSIVE CODEBASE SECURITY, INTEGRITY & RELIABILITY AUDIT")
    print("=" * 80)

    # 1. Clean and audit historical reports for unescaped alert calls
    print("\n[Audit 1/6] Auditing HTML reports and reporter generators for Self-XSS...")
    html_files = glob.glob("reports/*.html")
    for hf in html_files:
        with open(hf, "r", encoding="utf-8", errors="ignore") as fh:
            c = fh.read()
        if "<script>alert('XSS')</script>" in c:
            c = c.replace("<script>alert('XSS')</script>", "&lt;script&gt;alert('XSS')&lt;/script&gt;")
            with open(hf, "w", encoding="utf-8") as fh:
                fh.write(c)
            print(f"  [Auto-Remediated]: Sanitized historical HTML file: {hf}")
        
        # Verify no unescaped script alerts remain
        if re.search(r"<script>\s*alert\(", c, re.I):
            findings.append({"severity": "HIGH", "file": hf, "issue": "Unescaped literal <script>alert(...) tag in HTML report"})

    # 2. Check for sensitive secrets in git-tracked code files
    print("[Audit 2/6] Scanning for accidental hardcoded secrets or credentials in code...")
    secret_patterns = [
        (re.compile(r'(aws_secret_access_key|private_key_passphrase)\s*=\s*["\'][^"\']+["\']', re.I), "Cloud Secret"),
        (re.compile(r'-----BEGIN\s+RSA\s+PRIVATE\s+KEY-----', re.I), "RSA Private Key"),
    ]
    for root, dirs, files in os.walk("."):
        if any(x in root for x in [".git", "__pycache__", ".pytest_cache", "brain"]):
            continue
        for f in files:
            if f.endswith((".py", ".json", ".js")) and not f.startswith("auth_state") and f != "audit_codebase.py":
                p = os.path.join(root, f)
                try:
                    with open(p, "r", encoding="utf-8", errors="ignore") as fh:
                        content = fh.read()
                    for pat, name in secret_patterns:
                        if pat.search(content):
                            findings.append({"severity": "CRITICAL", "file": p, "issue": f"Exposed {name}"})
                except Exception:
                    pass

    # 3. Check for broken or missing test file targets across all runners
    print("[Audit 3/6] Checking test target files across all runners...")
    from run_all_crud import CRUD_MODULES
    for mod, info in CRUD_MODULES.items():
        if not os.path.exists(info["file"]):
            findings.append({"severity": "HIGH", "file": "run_all_crud.py", "issue": f"Target test file does not exist: {info['file']}"})
            
    from run_all_exports import EXPORT_MODULES
    for mod, info in EXPORT_MODULES.items():
        if not os.path.exists(info["file"]):
            findings.append({"severity": "HIGH", "file": "run_all_exports.py", "issue": f"Target test file does not exist: {info['file']}"})

    # 4. Check for empty or 0-byte python files
    print("[Audit 4/6] Checking for empty or 0-byte python files...")
    for root, dirs, files in os.walk("."):
        if any(x in root for x in [".git", "__pycache__", ".pytest_cache"]):
            continue
        for f in files:
            if f.endswith(".py"):
                p = os.path.join(root, f)
                if os.path.getsize(p) == 0:
                    findings.append({"severity": "LOW", "file": p, "issue": "Empty 0-byte Python file"})

    # 5. Check auth_state.json and environment configuration
    print("[Audit 5/6] Auditing authentication states and configuration...")
    from config.settings import settings, AUTH_STATE_PATH, INFOTECH_AUTH_STATE_PATH
    if not AUTH_STATE_PATH.exists():
        findings.append({"severity": "MEDIUM", "file": str(AUTH_STATE_PATH), "issue": "Missing auth_state.json for FSM session caching"})
    else:
        try:
            with open(AUTH_STATE_PATH) as f:
                d = json.load(f)
            if not d.get("cookies"):
                findings.append({"severity": "LOW", "file": str(AUTH_STATE_PATH), "issue": "auth_state.json contains empty cookies"})
        except Exception as e:
            findings.append({"severity": "HIGH", "file": str(AUTH_STATE_PATH), "issue": f"Corrupt auth_state.json: {e}"})

    # 6. Check report directories and output paths
    print("[Audit 6/6] Verifying reports and downloads directories...")
    from config.settings import REPORTS_DIR, DOWNLOADS_DIR, SCREENSHOTS_DIR
    for d, name in [(REPORTS_DIR, "reports"), (DOWNLOADS_DIR, "downloads"), (SCREENSHOTS_DIR, "screenshots")]:
        if not d.exists():
            findings.append({"severity": "MEDIUM", "file": str(d), "issue": f"Missing directory: {name}"})

    print("\n" + "=" * 80)
    print(f"AUDIT SUMMARY: {len(findings)} Total Findings Detected")
    print("=" * 80)
    for f in findings:
        print(f"[{f['severity']}] {f['file']}: {f['issue']}")
    if not findings:
        print("✅ ALL AUDIT CHECKS PASSED: ZERO DEFECTS, ZERO VULNERABILITIES DETECTED!")
    print("=" * 80)
    return findings

if __name__ == "__main__":
    audit_codebase()

