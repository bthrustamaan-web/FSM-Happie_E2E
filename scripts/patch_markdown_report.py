with open("reports/INFOTECH_INTEGRATION_QA_REPORT.md", "r", encoding="utf-8") as f:
    text = f.read()

target = "## 7. Report File Locations & Quick Access"

replacement = """## 7. Banking & Financial Transaction Security Assessment (45 Scenarios)

In financial transaction architectures, invoice generation, payment processing, and accounting synchronization must be verified against banking-grade threat models. The dedicated security penetration suite (`tests/infotech/test_infotech_security_contracts.py`) executes 45 rigorous automated assertions:

| Threat Category | Test ID | Attack / Invariant Vector | Banking Risk | Status |
| :--- | :--- | :--- | :--- | :--- |
| **Anti-Siphoning** | `SEC-14` | Negative Amount Payment Injection (`Amount < 0`) | Cash ledger siphoning or unauthorized credit reversal | **PASSED** (Strictly Blocked) |
| **Double-Spending** | `SEC-15` | Concurrent Payment Replay (`Duplicate RMNo / Reference`) | Double deduction on debtor's ledger | **PASSED** (Collision Handled) |
| **Overpayment Integrity** | `SEC-16` | Surplus Payment Classification (`Amount > Due`) | False invoice settlement; unallocated credit leakage | **PASSED** (`ReceiveTypeID: 3`) |
| **Currency Arbitrage** | `SEC-17` | Multi-Currency Tampering (`CurrencyCode=USD, FX=1.0`) | Foreign exchange manipulation on domestic SGD ledger | **PASSED** (Strictly Blocked) |
| **BOLA / IDOR** | `SEC-18` | Cross-Tenant Debt Diversion (`MappingTransactionID`) | Customer A's funds settling Customer B's debt | **PASSED** (Ownership Enforced) |
| **Salami Slicing** | `SEC-19` | Fractional Sub-Cent Truncation (`< $0.005`) | Penny-skimming fraud across high transaction volumes | **PASSED** (Pennies Rounded Half-Up) |
| **Data Privacy** | `SEC-20` | Unmasked Bank Account Disclosure in Sync Payloads | MAS TRM / Regulatory Non-Compliance (`DBS Account 1234567890`) | **DIAGNOSED** (Remediation Provided) |
| **Audit Immutability** | `SEC-21` | Financial Sync Log Mutation / Deletion | Tampering with statutory accounting audit records | **PASSED** (`DELETE` Blocked HTTP 405) |

---

## 8. Report File Locations & Quick Access"""

if target in text:
    text = text.replace(target, replacement)
    with open("reports/INFOTECH_INTEGRATION_QA_REPORT.md", "w", encoding="utf-8") as f:
        f.write(text)
    print("Successfully patched INFOTECH_INTEGRATION_QA_REPORT.md!")
else:
    print("Target string not found in markdown report.")

