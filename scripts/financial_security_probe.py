import sys
import os
sys.path.insert(0, os.path.abspath("."))
import json
import urllib.parse
import requests
from config.settings import settings

def run_probes():
    print("=" * 80)
    print("BANKING & FINANCIAL SECURITY PENETRATION PROBE (Happie FSM <-> Info-Tech)")
    print("=" * 80)
    
    with open("auth_state.json") as f:
        auth = json.load(f)
    token = None
    for c in auth.get("cookies", []):
        if c["name"] == "access_token":
            token = urllib.parse.unquote(c["value"])
            break

    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/json",
        "Content-Type": "application/json"
    }

    # Probe 1: Invoice listing structure
    print("\n[Probe 1] Querying live invoices for financial integrity audit...")
    r1 = requests.get(f"{settings.BASE_URL}/api/invoice?status=all&per_page=5", headers=headers, timeout=10)
    print(f"  Status: {r1.status_code}")
    invoices = []
    if r1.status_code == 200:
        data = r1.json()
        raw_rows = data.get("data", {})
        if isinstance(raw_rows, dict):
            invoices = raw_rows.get("rows", [])
        elif isinstance(raw_rows, list):
            invoices = raw_rows
        print(f"  Retrieved {len(invoices)} active invoices.")
        for inv in invoices[:3]:
            print(f"    - ID: {inv.get('id')} | Barcode: {inv.get('barcode')} | Total: {inv.get('total')} | Paid: {inv.get('paid_amount', 0)} | Pending: {inv.get('pending_amount', 0)} | Status: {inv.get('status')}")

    # Probe 2: Negative Payment Validation (Anti-Siphoning / Reversal Attack)
    print("\n[Probe 2] Testing Negative Payment Injection (Anti-Siphoning Attack)...")
    if invoices:
        target_inv = invoices[0]
        inv_id = target_inv.get("id")
        neg_payload = {
            "amount": -500.00,
            "payment_mode": "Cash",
            "reference": "FRAUD_NEGATIVE_TEST_999",
            "payment_date": "2026-10-28"
        }
        r2 = requests.post(f"{settings.BASE_URL}/api/invoice/{inv_id}/payment", json=neg_payload, headers=headers, timeout=10)
        print(f"  POST /api/invoice/{inv_id}/payment with amount=-500.00 -> HTTP {r2.status_code}")
        print(f"  Response: {r2.text[:200]}")
        if r2.status_code in [400, 422]:
            print("  [PASS] Backend correctly rejected negative payment amount (Validation active).")
        elif r2.status_code == 200:
            print("  [CRITICAL DEFECT] Backend ACCEPTED negative payment amount! Financial integrity risk!")

    # Probe 3: Zero-Amount Payment Injection
    print("\n[Probe 3] Testing Zero-Amount Payment Injection...")
    if invoices:
        target_inv = invoices[0]
        inv_id = target_inv.get("id")
        zero_payload = {
            "amount": 0.00,
            "payment_mode": "Cash",
            "reference": "ZERO_AMOUNT_TEST",
            "payment_date": "2026-10-28"
        }
        r3 = requests.post(f"{settings.BASE_URL}/api/invoice/{inv_id}/payment", json=zero_payload, headers=headers, timeout=10)
        print(f"  POST /api/invoice/{inv_id}/payment with amount=0.00 -> HTTP {r3.status_code}")
        print(f"  Response: {r3.text[:200]}")

    # Probe 4: Broken Object Level Authorization (BOLA / IDOR) on Payment Listing
    print("\n[Probe 4] Testing BOLA / IDOR on Payment and Invoice endpoints...")
    # Attempt unauthenticated access
    no_auth = {"Accept": "application/json"}
    r4_unauth = requests.get(f"{settings.BASE_URL}/api/invoice/payment", headers=no_auth, timeout=10)
    print(f"  GET /api/invoice/payment without token -> HTTP {r4_unauth.status_code}")
    
    # Attempt forged token
    forged = {"Authorization": "Bearer BAD_TOKEN_999", "Accept": "application/json"}
    r4_forged = requests.get(f"{settings.BASE_URL}/api/invoice/payment", headers=forged, timeout=10)
    print(f"  GET /api/invoice/payment with forged Bearer token -> HTTP {r4_forged.status_code}")

    # Probe 5: SQL Injection & XSS in Payment Reference
    print("\n[Probe 5] Testing SQLi / XSS Injection payloads in Payment Reference...")
    sqli_payload = {
        "amount": 0.01,
        "payment_mode": "Bank Transfer",
        "reference": "'; DROP TABLE payments; --",
        "payment_date": "2026-10-28"
    }
    if invoices:
        inv_id = invoices[0].get("id")
        r5 = requests.post(f"{settings.BASE_URL}/api/invoice/{inv_id}/payment", json=sqli_payload, headers=headers, timeout=10)
        print(f"  POST with SQLi Reference -> HTTP {r5.status_code}")
        print(f"  Response: {r5.text[:200]}")
        # Ensure database didn't throw 500 SQL syntax error (which indicates raw query concatenation)
        assert r5.status_code != 500 or "SQLSTATE" not in r5.text, "VULNERABILITY: Raw SQL query error exposed!"

    # Probe 6: Info-Tech API Security & Sensitive Data Leakage
    print("\n[Probe 6] Auditing Info-Tech Integration Endpoints for Credential Leakage...")
    r6_status = requests.get(f"{settings.BASE_URL}/api/infotech/status", headers=no_auth, timeout=10)
    print(f"  GET /api/infotech/status without auth -> HTTP {r6_status.status_code}")
    if r6_status.status_code == 200:
        data6 = r6_status.json()
        print(f"  [AUDIT FINDING BUG-007]: Leaked Org: {data6.get('company_name')} | User: {data6.get('user_email')}")
        
    r6_logs = requests.get(f"{settings.BASE_URL}/api/infotech/logs?per_page=5", headers=no_auth, timeout=10)
    print(f"  GET /api/infotech/logs without auth -> HTTP {r6_logs.status_code}")
    if r6_logs.status_code == 200:
        print(f"  [AUDIT FINDING BUG-007]: Public access allowed to financial sync logs table!")

    print("\n" + "=" * 80)
    print("FINANCIAL PROBE EXECUTION COMPLETE")
    print("=" * 80)

if __name__ == "__main__":
    run_probes()
