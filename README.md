# Happie FSM Enterprise Test Automation & Cloud Integration Framework

An enterprise-grade test automation, full-dataset validation, and cloud integration assurance framework built with **Python**, **Playwright**, **Pandas**, and **Pytest**, designed for **Happie FSM** and **Info-Tech Accounting Cloud**.

> 📘 **Complete Functional Handover Guide (No-Code)**: See [docs/HAPPIE_FSM_COMPLETE_FUNCTIONAL_DOCUMENTATION.pdf](docs/HAPPIE_FSM_COMPLETE_FUNCTIONAL_DOCUMENTATION.pdf) (25-page end-to-end business walkthrough covering 23 modules with SVG flow diagrams & live UI screenshots) or open [docs/download_functional_documentation.html](docs/download_functional_documentation.html) in a browser for a 1-click PDF download. For the QA technical guide, see [docs/MODULES_DOCUMENTATION.md](docs/MODULES_DOCUMENTATION.md).

This platform provides end-to-end quality assurance across the entire enterprise ERP stack:
1. **Interactive Two-Tier Master QA Cockpit**: Unified visual navigation with dynamic model sub-navbars, lightbox enlarged screenshot previews across every report, and an embedded `.webm` Video Proof theater.
2. **13 Core FSM CRUD Business Modules (138 Tests)**: Full lifecycle validation (Create, Read, Update, Delete, Status Transitions, and Relational Cascades) with step-by-step UI screenshots and recorded execution videos.
3. **Master Export Validation Suite (137 Columns)**: Column-by-column schema and row-by-row accuracy verification across Customer (40 cols), Quotation (37 cols), Invoice (45 cols), and Payment (15 cols) Excel exports.
4. **Full-System API HTTP 200 Verification (`190` Endpoints)**: Automated read-only health & JSON contract audit across 8 API domains (Auth, Settings, CRM, Sales, Catalog, Calendar, Operations, and Info-Tech).
5. **Info-Tech Accounting Cloud Integration**: 505 deep synchronization scenarios spanning 8 scoped architectural models with live side-by-side evidence proofs.
6. **Invoice Calculation Matrix ($30 Tax Adjustment)**: 67 exhaustive mathematical test cases auditing subtotal, GST 9% penny precision, developer's synthetic $30 0% tax adjustment ("ZR"), and status mutations.
7. **Enterprise Security Penetration Audits**: OWASP penetration tests verifying SQLi, Polyglot XSS, IDOR/BOLA multi-tenant isolation, JWT token TTL, and financial audit immutability.
8. **Live Playwright Video Proof (`146+` Recordings)**: Automatic `1280×720` `.webm` screen recordings captured per browser test with module filters (`CRUD`, `Exports`, `Info-Tech`) and fullscreen playback.
9. **Defect Playbook & Fix Verification**: Reproductions, audit logs, and verified production code fixes for BUG-INFOTECH-001 through BUG-INFOTECH-007.

---

## 🏛️ System Architecture & Cockpit Hierarchy

The framework is unified under a zero-latency, high-performance **Two-Tier Visual Navigation Architecture**:

```
LEVEL 1: FUNCTIONAL TESTING NAVBAR (Sticky Top)
[ 🛠️ CRUD Testing ] [ 📊 Export Testing ] [ 🌐 API Tests (200) ] [ ⚡ Info-Tech Integration ] [ 🧮 Invoice Calculations ] [ 🛡️ Security Penetration ] [ 🐛 Defect Playbook ] [ 🎬 Video Proof ]
        │
        ▼ (Dynamic Context-Aware Switch)
LEVEL 2: DYNAMIC MODEL SUB-NAVBAR (With Lightbox Screenshots & Video Proofs)
├── CRUD Testing ────────► [ 👥 Customers ] [ 🧾 Invoices ] [ 📑 Quotations ] [ 📦 Products ] [ 🔧 Services ]
│                          [ ⚙️ Spare Parts ] [ 🏢 Customer Assets ] [ 🚜 Company Assets ] [ 👷 Technicians ]
│                          [ 🎯 Projects ] [ 📍 Sites ] [ 🚚 Suppliers ] [ 📅 Leaves ]
├── Export Testing ──────► [ 📊 Master Overview ] [ 👥 Customers (40 Cols) ] [ 📑 Quotations (37 Cols) ]
│                          [ 🧾 Invoices (45 Cols) ] [ 💳 Payments (15 Cols) ]
├── API Tests (200) ─────► [ ✅ All 190 Cases ] [ 🔐 Auth & Users ] [ ⚙️ Settings ] [ 👥 CRM ] [ 🧾 Sales ]
│                          [ 📦 Catalog & Assets ] [ 📅 Calendar & Visits ] [ 👷 Operations ] [ ⚡ Info-Tech ]
├── Info-Tech Sync ──────► [ 📋 All Scenarios (505) ] [ 🧾 Invoices Sync (177) ] [ 💳 Payments Sync (98) ]
│                          [ 🛡️ Security Contracts (47) ] [ 👥 Customers Sync (45) ] [ 📦 Products & Items (50) ]
│                          [ 🤖 Workflows (81) ] [ 🐛 Defect Playbook (7) ]
├── Calculations ────────► [ 🧮 Full Matrix (67) ] [ 💵 $30 0% Tax Adj ("ZR") ] [ 🎯 GST 9% Precision ]
│                          [ 🔄 Status Mutations ] [ ➕ Multi-Line Summation ]
├── Security Audits ─────► [ 🛡️ Master PenTest (21) ] [ 💉 SQLi & Polyglot XSS ] [ 🔑 IDOR/BOLA Prevention ]
│                          [ ⏱️ Token TTL & Auth ] [ 📜 Audit Immutability ]
├── Defect Playbook ─────► [ 🐛 All 7 Defects ] [ 🔴 BUG-001 ] ... [ 🔴 BUG-007 ]
└── Video Proof ─────────► [ 🎬 All Execution Videos ] [ 🛠️ CRUD Videos ] [ 📊 Export Videos ] [ ⚡ Info-Tech UI Videos ]
```

---

## 📦 Core Testing Pillars

### 1. 🛠️ 14 Core FSM CRUD Business Modules
Every business entity is validated end-to-end with automated screenshot capture, modal lifecycle assertions, and database relational cascades:
- **Customers & Sites** (`customer_crud_report.html` - 14 Scenarios): Profiles, Singapore UEN/Postal syntax, contact person cascades, billing address sync, and soft deactivation/reactivation.
- **Sales Invoices & Credit Notes** (`invoice_crud_report.html` - 22 Scenarios): Draft generation, multi-line additions, tax calculations, credit note deductions, and status mutations.
- **Commercial Quotations** (`quotation_crud_report.html` - 18 Scenarios): Multi-item quotes, versioning revisions, percentage discounts, terms, and conversion into confirmed invoices.
- **Products Catalog** (`product_crud_report.html` - 15 Scenarios): Physical stock, SKU codes, barcode binds, pricing tiers, and remote ItemID bindings.
- **Services & Labor** (`service_crud_report.html` - 15 Scenarios): Billable technician labor, hourly rates, service catalogs, and work order tracking.
- **Spare Parts** (`part_crud_report.html` - 12 Scenarios): Replacement components, equipment compatibility, cost margins, and stock allocations.
- **Customer Installed Assets** (`customer_asset_crud_report.html` - 16 Scenarios): Client machinery, serial numbers, warranty bindings, and service history.
- **Company Fleet & Tools** (`asset_crud_report.html` - 15 Scenarios): Vehicles, calibration maintenance schedules, and availability statuses.
- **Field Technicians** (`technician_crud_report.html` - 15 Scenarios): Engineer profiles, skill certifications, license expiries, and geographic territories.
- **Turnkey Projects** (`project_crud_report.html` - 14 Scenarios): Milestone management, task schedules, and stage completions.
- **Sites & Locations** (`site_crud_report.html` - 13 Scenarios): Physical addresses, geocodes, contact phones, and access instructions.
- **Suppliers & Vendors** (`supplier_crud_report.html` - 14 Scenarios): Vendor directories, payment credit terms, currencies, and requisition linkages.
- **Technician Leaves** (`leave_crud_report.html` - 12 Scenarios): PTO requests, medical certificates, manager approval workflows, and calendar blockouts.

---

### 2. 📊 Master Export Validation Suite (115 Columns)
Automated schema validation, row-by-row cell comparison, and discrepancy evaluation across all export streams:
- **Master All-Exports Dashboard** (`all_exports_master_report.html`): Consolidated health overview of all 4 suites.
- **Customer Export** (`customer_export_report.html`): 18 columns × 6,233 live database records (99.95% accuracy).
- **Quotation Export** (`quotation_export_report.html`): 37 columns covering amounts, line item arrays, tax totals, terms, and customer details.
- **Invoice Export** (`invoice_export_report.html`): 45 columns auditing total amounts, balance due, GST calculations, and payment statuses.
- **Payment Export** (`payment_export_report.html`): 15 columns validating transaction IDs, payment modes, references, amounts, and dates.

---

### 3. ⚡ Info-Tech Accounting Cloud Integration (505 Scenarios)
A deep integration verification suite for the cloud accounting gateway between Happie FSM and Info-Tech Accounting:
- **Invoices Sync (177 Tests)**: Draft, Sent, Paid, Void, Part-Paid status synchronizations, credit notes against invoices, and remote transaction ID bindings.
- **Payments & Receive Money (98 Tests)**: Partial settlements ($500.00), overpayments triggering amber `[Op]` badges, deletion reversals, and balance restorations.
- **Security Contracts (47 Tests)**: OAuth bearer token validation, multi-tenant isolation (Tenant 1027, SGD), and payload guardrails.
- **Customers Sync (45 Tests)**: Customer (Company & Individual) full CRUD lifecycles, Info-Tech Contacts sync (`/contact/contactview` via `CreateUpdateContacts` API), 18-point field parity & gap matrix, Singapore UEN/ACRA compliance, contact person cascades, and prerequisite invoice cascade.
- **Products & Items Sync (50 Tests)**: Full CRUD for Products, Services, and Spare Parts with live Info-Tech sync verification, 15-field accounting schema matrix, unwritten field gap analysis, and mandatory sync gate enforcement.
- **Automated Workflows (81 Tests)**: Quotation-to-invoice transitions, webhook triggers, batch sync, and retry queues.
- **Defects Playbook (7 Bugs)**: Reproduction playbooks and verified code fixes for BUG-INFOTECH-001 through 007.

#### Customers ↔ Info-Tech Contacts Sync Matrix & 18-Point Field Parity:
| Info-Tech Field | Happie FSM Field | Parity & Gap Status | Happie Sample | Info-Tech Synced Value | Mandatory Rule & Accounting Impact |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `contactID` | `infotech_id` | **✅ MATCHED** | `None` ➔ `5867` | `5867` | **Bi-directional Key.** Persisted in customer profile; blocks invoice sync if absent. |
| `contactName` | `display_name` | **✅ MATCHED** | `Apex Oceanic Pte Ltd` | `Apex Oceanic Pte Ltd` | **Mandatory.** Primary display name in Info-Tech contacts ledger and sales invoices. |
| `companyName` | `company_name` / `display_name` | **✅ MATCHED** | `Apex Oceanic Marine Solutions` | `Apex Oceanic Marine Solutions` | Full legal registered entity name. Falls back to `display_name` for Individual customers. |
| `contactCode` | `barcode` | **🔄 SANITIZED** | `C-6240` | `C6240` | **Mandatory.** Unique customer code. Hyphens stripped to conform to schema. |
| `accountNumber` | `barcode` | **🔄 MIRRORED** | `C-6240` | `C6240` | Mirrored from sanitized contact code for chart of accounts sub-ledger reconciliation. |
| `email` | `primary_email` / `company_email`| **✅ MATCHED** | `ops@apexoceanic.sg` | `ops@apexoceanic.sg` | **Mandatory for Company.** Electronic statement and invoice delivery destination. |
| `phone` | `primary_phone` / `company_number`| **🔄 FORMATTED**| `+65-81148978` | `81148978` | Singapore 8-digit phone format; international prefix stripped. |
| `mobile` | `company_number2` | **🔄 FORMATTED**| `+65-96543210` | `96543210` | Secondary mobile contact for SMS dispatch and field notifications. |
| `directDial` | `company_number` | **✅ MATCHED** | `81148978` | `81148978` | Direct desk line mapped from primary business telephone number. |
| `fax` | `company_fax` | **⚙️ OPTIONAL** | `65551234` | `65551234` | Legacy facsimile line; defaulted empty if unwritten. |
| `contactGroupID`| Fixed Constant (Group 1) | **⚙️ HARDCODED (1)**| Category `"Customer"` | `1` (Customers Group) | **Mandatory.** Fixed ID 1 isolates customers from vendor accounts (Group 2). |
| `isActive` | `activated` | **✅ MATCHED** | `1` (Active) | `true` | Soft-deletion flag. Inactive customers (`false`) are hidden from invoice creation. |
| `busRegNumber` | `company_uen` | **✅ MATCHED** | `20275819K` | `20275819K` | **Mandatory for Company.** Singapore ACRA UEN for IRAS tax reporting. |
| `website` | `company_website` | **✅ MATCHED** | `https://apexoceanic.sg` | `https://apexoceanic.sg` | Corporate website URL for credit evaluation and vendor master audit. |
| `postalAddress`| Billing Address | **🔄 MAPPED** | `12 Marina Blvd, #18-01, 018982`| `12 Marina Blvd, #18-01, 018982, SG` | **Mandatory for Invoicing.** Official billing domicile rendered on tax invoices. |
| `streetAddress`| Shipping Address | **🔄 MAPPED** | `Jurong Port Road Berth 4, 619110` | `Jurong Port Road Berth 4, 619110, SG` | Physical delivery destination for equipment and spare parts. |
| `personDetailTable`| `persons[]` | **🔄 RELATIONAL** | `David Tan (Lead Ops)` | `[{"firstName": "David", ...}]` | Relational array of authorized contact persons associated with customer. |
| `default / includeInEmails`| `primary: true` | **✅ MATCHED** | `primary: 1` | `default: true, includeInEmails: true` | Designated primary contact person receives electronic invoices automatically. |

#### Products, Services & Parts Sync Matrix & Field Parity:
| Field Name | Type / Format | Info-Tech Status | Happie FSM Status | Sync Mapping / Requirement |
| :--- | :--- | :--- | :--- | :--- |
| `ItemCode` | String (<= 50 chars) | **Mandatory** (Unique Key) | Auto/Manual (`barcode`) | Maps 1:1 to Info-Tech ItemCode |
| `ItemName` | String | **Mandatory** | Captured (`name`/`title`) | Maps 1:1 to Info-Tech ItemName |
| `SalesUnitPrice` | Decimal (>= 0.00) | **Mandatory** (Sales) | Captured (`selling_price`) | Maps 1:1 to Info-Tech UnitPrice |
| `PurchaseUnitPrice` | Decimal (>= 0.00) | Optional / Cost | Captured (`purchase_cost`) | Maps 1:1 to Info-Tech CostPrice |
| `TaxCode` | Code (`SR`, `ZR`, `ES33`, `DS`) | **Mandatory** | Stored as Tax ID | Mapped to Singapore IRAS GST Codes |
| `SalesAccount` | GL Code (e.g. 4000/200) | **Mandatory** | **Gap (Unwritten in FSM)** | Defaults to revenue code `200` |
| `PurchaseAccount` | GL Code (e.g. 5000/300) | Required (PO) | **Gap (Unwritten in FSM)** | Defaults to expense code `5000` |
| `InventoryAssetAccount`| GL Code (e.g. 1400) | Required (Stock) | **Gap (Unwritten in FSM)** | Required when `manage_stock=1` |
| `UOM` | Code (`UNIT`, `PCS`, `HR`) | Standardized | Captured (`unit`) | Standardized unit of measurement |
| `IsSales` | Boolean | **Mandatory** | Inferred (`is_sellable`) | Boolean flag for sales invoices |
| `IsPurchase` | Boolean | **Mandatory** | **Gap (Unwritten in FSM)** | True for goods and spare parts |
| `IsActive` | Boolean | **Mandatory** | Captured (`activated`) | Mirrors active/inactive lifecycle |
| `CurrencyCode` | Code (`SGD`) | **Mandatory** | System Setting (`SGD`) | Strict Singapore Dollar standard |

---

### 4. 🧮 Invoice Calculation Matrix & $30 Adjustment (67 Scenarios)
Specialized mathematical suite validating financial integrity and edge cases:
- **Developer's Synthetic Adjustment**: Addition of a third line item named **"Adjustment" for $30.00 with 0% tax ("ZR")**, increasing the Info-Tech subtotal to $3,030.00 and making the Total exactly $3,300.00, perfectly matching FSM.
- **GST 9% Penny Precision**: Arithmetic verification of Singapore GST 9% calculations, banker's rounding edge cases, zero-tax lines, and multi-line item summation.
- **Status Lifecycle Recalculations**: Mathematical re-evaluations across status transitions: `DRAFT` ➔ `SENT` ➔ `PAID` ➔ `PARTIALLY PAID` ➔ `VOID`.

---

### 5. 🛡️ Security Penetration Audits (21 OWASP Audits)
Enterprise security and penetration test suite covering:
- **SQL Injection**: Payloads tested against customer lookup, invoice filtering, and payment search parameters.
- **Polyglot XSS**: Script tags, SVG vectors, and event handler injection strings in line item descriptions, notes, and addresses.
- **IDOR / BOLA Prevention**: Verification that cross-tenant record IDs (`ContactID`, `InvoiceTransID`) cannot be accessed or modified.
- **Token Lifecycle & Replay Protection**: Validation of expired JWTs, revoked bearer tokens, and malformed authorization headers.
- **Financial Audit Log Immutability**: Verification that payment audit logs and sync history cannot be tampered with or deleted.

---

### 6. 🐛 Scoped Defect Playbook (BUG-INFOTECH-001 to 007)
Documented root cause analysis, reproduction steps, and verified production code fixes:
1. **BUG-INFOTECH-001**: Line item code truncation when length exceeds 20 characters.
2. **BUG-INFOTECH-002**: Credit Note status 3 vs `Awaiting Payment` amber `Cr` badge rendering mismatch.
3. **BUG-INFOTECH-003**: Customer overpayment locking remote sync instead of creating surplus credit.
4. **BUG-INFOTECH-004**: One-cent variance between FSM line-item tax sum and Info-Tech total tax computation.
5. **BUG-INFOTECH-005**: Zero-rated tax lines discarded during remote invoice payload construction.
6. **BUG-INFOTECH-006**: Customer sync failure when contact person has an empty email address.
7. **BUG-INFOTECH-007**: FSM balance restored but Info-Tech invoice remaining in Paid state upon payment deletion.

---

## 📁 Repository Directory Layout

```
infotech/
├── config/
│   ├── __init__.py
│   └── settings.py                     # Central environment configuration & endpoints
├── pages/                              # Page Object Model (POM)
│   ├── base_page.py                    # Core Playwright driver, waits, screenshot engine
│   ├── login_page.py                   # Authentication & session token caching
│   ├── customer_page.py                # Customer UI & table scraping
│   ├── quotation_page.py               # Quotation UI & export modals
│   ├── invoice_page.py                 # Invoice UI & export modals
│   ├── payment_page.py                 # Payment UI & export modals
│   └── export_hub_page.py              # Central Export Hub tracking
├── services/                           # Business Logic & Report Generation
│   ├── master_enterprise_reporter.py   # Two-Tier Visual Master Cockpit generator
│   ├── infotech_reporter.py            # Info-Tech Cloud Accounting report engine
│   ├── invoice_calculation_reporter.py # 67-scenario calculation matrix generator
│   ├── html_reporter.py                # CRUD & Export HTML report builder
│   ├── full_dataset_validator.py       # Customer 18-column validator
│   ├── quotation_validator.py          # Quotation 37-column validator
│   ├── invoice_validator.py            # Invoice 45-column validator
│   └── payment_validator.py            # Payment 15-column validator
├── tests/                              # Automated Pytest Test Suites
│   ├── infotech/
│   │   ├── test_infotech_integration.py          # 425 Info-Tech scenarios
│   │   ├── test_infotech_security.py   # 21 security penetration tests
│   │   ├── test_infotech_defects.py  # 7 defect reproduction tests
│   │   └── test_invoice_calculation_matrix.py    # 67 calculation matrix tests
│   ├── test_customer_export.py
│   ├── test_quotation_export.py
│   ├── test_invoice_export.py
│   └── test_payment_export.py
├── e2e/                                # Playwright TypeScript E2E Specs
│   ├── example.spec.ts
│   └── test-1.spec.ts
├── reports/                            # Visual HTML Reports & Evidence Screenshots
│   ├── master_enterprise_report.html   # Primary Two-Tier Unified Master QA Cockpit
│   ├── infotech_report.html            # Info-Tech Cloud Accounting Integration Report
│   ├── invoice_calculation_report.html # Invoice Calculation Matrix Report
│   ├── infotech_security_audit_report.html # Security Penetration Audit Report
│   ├── all_exports_master_report.html  # Export Master Dashboard
│   ├── customer_crud_report.html       # Customer CRUD Report (with screenshots)
│   ├── invoice_crud_report.html        # Invoice CRUD Report (with screenshots)
│   └── ... (additional module reports)
├── screenshots/                        # Step-by-step UI execution screenshots
├── run_master_report.py                # Unified Master Cockpit generator & browser launcher
├── run_master_report.bat               # Windows 1-click batch launcher
├── run_infotech_tests.py               # Info-Tech test suite runner
├── run_invoice_calculation_tests.py    # Invoice calculation test runner
├── playwright.config.ts                # Playwright configuration
├── package.json                        # Node dependencies & Playwright scripts
├── requirements.txt                    # Python dependencies
└── README.md                           # Framework documentation
```

---

## 🚀 Execution & Quickstart

### 1. Prerequisites
- Python 3.10+
- Node.js 18+ (for Playwright TypeScript test runner)
- Git

### 2. Installation
```powershell
# Clone the repository
git clone https://github.com/bthrustamaan-web/FSM-Happie_E2E.git
cd infotech

# Install Python dependencies
pip install -r requirements.txt

# Install Playwright browser binaries
playwright install chromium

# Install Node dependencies
npm install
```

### 3. Open the Two-Tier Master QA Cockpit
Launch the unified master report in Chrome:
```powershell
python run_master_report.py --open
```
*(Or double-click `run_master_report.bat` on Windows)*

---

### 4. Running Test Suites

#### A. Run All 13 Core FSM CRUD Business Modules (138 Scenarios)
Executes all end-to-end CRUD suites across Customer, Product, Service, Part, Quotation, Invoice, Technician, Asset, Customer Asset, Leave, Project, Site, and Supplier:
```powershell
# Run all 13 CRUD suites
python run_all_crud.py

# Run with halt on first failure
python run_all_crud.py -x

# Run specific modules (comma-separated)
python run_all_crud.py --module customer,quotation,invoice,supplier,technician

# List all available CRUD modules
python run_all_crud.py --list
```

#### B. Run All Export Automation Suites (With Full Dataset 16-Column Verification)
Executes Customer, Quotation, Invoice, and Payment export tests with real Excel downloads, schema validation, and database reconciliation:
```powershell
# Run all 4 export suites and generate All-Exports Master Dashboard
python run_all_exports.py

# Run all 4 exports + Info-Tech Cloud Accounting integration
python run_all_exports.py --include-infotech

# Run specific export modules (e.g. Customer and Invoice)
python run_all_exports.py --module customer,invoice

# Run with auto-open dashboard in browser
python run_all_exports.py --open
```

#### C. Run Info-Tech Cloud Accounting Integration Suite (505 Scenarios)
```powershell
# Run Customer to Contacts CRUD & 18-Point Sync Matrix (100% Passed)
python -m pytest tests/infotech/test_infotech_customer_contacts_sync_matrix.py -v -s

# Run Items Sync Matrix (Products, Services, Spare Parts)
python -m pytest tests/infotech/test_infotech_items_sync_matrix.py -v -s

# Run Automated Sync Workflows & Trigger Events
python -m pytest tests/infotech/test_infotech_workflows.py -v -s

# Run Defect Playbook Reproduction Tests
python -m pytest tests/infotech/test_infotech_defects.py -v -s

# Run full consolidated Info-Tech test suite & audit runner
python run_infotech_tests.py

# Re-generate Info-Tech report only from cached audit runs
python run_infotech_tests.py --report-only
```

#### D. Run Enterprise Security & Penetration Audits (OWASP Top 10)
```powershell
# Run all 45 security contract & penetration tests (SQLi, XSS, IDOR/BOLA, Auth TTL)
python -m pytest tests/infotech/test_infotech_security.py -v -s
```

#### E. Run Invoice Calculation Matrix Suite (67 Tests)
```powershell
# Audit subtotal summation, GST 9% penny precision, and developer's $30 0% tax adjustment ("ZR")
python run_invoice_calculation_tests.py
```

#### F. Run Full-System API HTTP 200 Verification Suite (190 Endpoints)
```powershell
# Audit all 190 read-only FSM & Info-Tech endpoints and generate api_health_200_report.html
python run_api_health_tests.py
```

#### G. Generate & Launch Master Enterprise Report (With Video Proof)
Consolidates API Health, CRUD, Export, Info-Tech, Calculation, Security, and recorded `.webm` Video Proof galleries into a unified executive cockpit:
```powershell
# Generate master report (auto-rebuilds video_proof_report.html from recorded .webm files)
python run_master_report.py

# Generate and immediately open in default browser
python run_master_report.py --open
```

#### H. Single All-in-One Command (Chain Everything, Record Videos & Launch Cockpit)
Run every suite sequentially (capturing `.webm` execution videos automatically into `reports/videos/`) and open the Master Cockpit:
```powershell
python run_api_health_tests.py; python run_all_crud.py; python run_all_exports.py; python run_infotech_tests.py; python run_invoice_calculation_tests.py; python services/generate_security_report.py; python run_master_report.py --open
```

#### I. Run Individual Module CRUD Suites Directly with Pytest
```powershell
pytest tests/customer/test_customer_crud.py -v -s
pytest tests/quotation/test_quotation_crud.py -v -s
pytest tests/invoice/test_invoice_crud.py -v -s
pytest tests/technician/test_technician_crud.py -v -s
pytest tests/asset/test_asset_crud.py -v -s
pytest tests/customer_asset/test_customer_asset_crud.py -v -s
pytest tests/leave/test_leave_crud.py -v -s
pytest tests/project/test_project_crud.py -v -s
pytest tests/site/test_site_crud.py -v -s
pytest tests/supplier/test_supplier_crud.py -v -s
pytest tests/product/test_product_crud.py -v -s
pytest tests/service/test_service_crud.py -v -s
pytest tests/part/test_part_crud.py -v -s
```

---

## 📊 Key Report Files

All generated reports are self-contained HTML files located in the `reports/` folder:

| Report Name | Description | Key Metric |
| :--- | :--- | :--- |
| **`master_enterprise_report.html`** | Two-Tier Interactive QA Cockpit | Unified View across all suites + Video Proof |
| **`video_proof_report.html`** | Playwright Screen Recording Theater (`.webm` @ 1280×720) | 146 Recorded Execution Videos (`CRUD`, `Exports`, `Info-Tech`) |
| **`api_health_200_report.html`** | Full-System API HTTP 200 Verification Dashboard | 190 / 190 Endpoints Passed (100%) |
| **`infotech_report.html`** | Info-Tech Accounting Cloud Integration & Items Compare | 505 Scenarios (425 Pytest + 80 Matrix) |
| **`invoice_calculation_report.html`** | Invoice Calculation & $30 Adjustment Matrix | 67 Tests (100% Pass) |
| **`infotech_security_audit_report.html`**| Enterprise Penetration & OWASP Security Audit | 21 Audits (100% Passed) |
| **`all_exports_master_report.html`** | Export Quality & Column Schema Dashboard | 4 Suites, 137 Columns (100% Fidelity) |
| **`customer_crud_report.html`** | Customer Profile & Multi-Site CRUD Lifecycle | 14 Scenarios with UI Screenshots |
| **`invoice_crud_report.html`** | Sales Invoices & Credit Notes CRUD Lifecycle | 22 Scenarios with UI Screenshots |
| **`quotation_crud_report.html`** | Commercial Quotations & Revision Workflow | 18 Scenarios with UI Screenshots |
