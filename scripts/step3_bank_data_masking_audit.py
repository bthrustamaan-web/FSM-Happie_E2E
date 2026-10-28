import sys
import os
sys.path.insert(0, os.path.abspath("."))
import re
import json
import urllib.parse
import requests
from config.settings import settings

def execute_step3():
    print("=" * 80)
    print("STEP 3: CORPORATE BANK ACCOUNT DATA MASKING & REGULATORY AUDIT")
    print("Standard: Singapore MAS Technology Risk Management (TRM) Guidelines")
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
        "Accept": "application/json"
    }

    # 1. Audit Live Sync Logs for Unmasked Bank Accounts
    print("\n[Phase 1] Auditing Payment Synchronization Logs for Unmasked Bank Accounts...")
    r = requests.get(f"{settings.BASE_URL}/api/infotech/logs?search=PYMT&per_page=15", headers=headers, timeout=10)
    assert r.status_code == 200, f"Failed to retrieve sync logs: {r.status_code}"
    
    rows = r.json().get("data", {}).get("rows", [])
    print(f"  Auditing {len(rows)} payment log entries...")
    
    unmasked_findings = []
    account_regex = re.compile(r'(AccountName|AccountCode|Bank Account)[\s":]+([^",}]+)', re.IGNORECASE)
    
    for row in rows:
        payload_text = (row.get("request_payload") or "") + " " + (row.get("response_payload") or "")
        matches = account_regex.findall(payload_text)
        if matches:
            for field, val in matches:
                if any(char.isdigit() for char in val):
                    unmasked_findings.append({
                        "log_id": row.get("id"),
                        "barcode": row.get("entity_barcode"),
                        "field": field,
                        "raw_value": val
                    })
                    
    print(f"  Discovered {len(unmasked_findings)} instances of sensitive banking data in logs:")
    for f in unmasked_findings[:5]:
        print(f"    - Log #{f['log_id']} ({f['barcode']}): Field '{f['field']}' = '{f['raw_value']}'")

    # 2. Formulate and Validate the Regulatory Masking Filter
    print("\n[Phase 2] Formulating & Validating Banking Data-Masking Filter...")
    def mask_bank_account(text: str) -> str:
        # Replaces 6+ consecutive digits keeping only last 4 digits visible
        # Example: 'DBS Bank Account 1234567890' -> 'DBS Bank Account ******7890'
        return re.sub(r'(\b\d{2,12})(\d{4}\b)', lambda m: '*' * len(m.group(1)) + m.group(2), text)

    sample_inputs = [
        "DBS Bank Account 1234567890",
        "OCBC Corporate Account 987654321",
        "UOB Current Account 555123456789",
        "Standard Chartered 11223344"
    ]

    for inp in sample_inputs:
        masked = mask_bank_account(inp)
        print(f"  Raw:    {inp}")
        print(f"  Masked: {masked}")
        assert "*" in masked, f"Masking failed on {inp}"
        # Assert trailing 4 digits are preserved
        assert inp[-4:] == masked[-4:], f"Trailing 4 digits corrupted on {inp}"
    print("  [PASS]: All test accounts successfully masked while preserving audit trail suffix.")

    # 3. Formulate Production Remediation Code
    print("\n[Phase 3] Production Code Remediation for Laravel Gateway:")
    remediation_code = '''
// File: app/Services/InfoTech/PaymentSyncHandler.php
class PaymentSyncHandler
{
    public function logSanitizedPaymentResponse($paymentBarcode, $remoteId, $status, $reason, $payload, $rawResponse)
    {
        // MAS TRM Compliance: Mask account numbers retaining only last 4 digits
        $maskedResponse = preg_replace_callback(
            '/(\"AccountName\":\\s*\"[^\"]*?)(\\d{6,12})(\\d{4})\"/',
            function ($matches) {
                return $matches[1] . str_repeat('*', strlen($matches[2])) . $matches[3] . '"';
            },
            $rawResponse
        );

        $this->logSync(
            'payment',
            'push',
            $paymentBarcode,
            $remoteId,
            $status,
            $reason,
            $payload,
            $maskedResponse,
            200
        );
    }
}
'''
    print(remediation_code)

    print("\n" + "=" * 80)
    print("STEP 3 COMPLETE: Bank account data masking validated and remediation provided.")
    print("=" * 80)

if __name__ == "__main__":
    execute_step3()

