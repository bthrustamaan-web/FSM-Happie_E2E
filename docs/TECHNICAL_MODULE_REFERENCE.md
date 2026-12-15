# Happie FSM Automation Framework — Complete Module Documentation

This document provides a complete, file-verified technical reference for **every module** in the Happie FSM Enterprise Test Automation, Full-Dataset Export Validation, Financial Calculation, Security Penetration, and Info-Tech Accounting Integration framework.

---

## Table of Contents

1. [Framework Architecture Overview](#1-framework-architecture-overview)
2. [Configuration & Shared Test Fixtures](#2-configuration--shared-test-fixtures)
3. [Core Foundation Page Objects & Utilities](#3-core-foundation-page-objects--utilities)
4. [Core FSM Business CRUD Modules (13 Modules)](#4-core-fsm-business-crud-modules-13-modules)
   - [4.1 Customer Module](#41-customer-module)
   - [4.2 Product Module](#42-product-module)
   - [4.3 Service Module](#43-service-module)
   - [4.4 Spare Part Module](#44-spare-part-module)
   - [4.5 Quotation Module](#45-quotation-module)
   - [4.6 Invoice Module](#46-invoice-module)
   - [4.7 Field Technician Module](#47-field-technician-module)
   - [4.8 Company Own Asset Module](#48-company-own-asset-module)
   - [4.9 Customer Asset Module](#49-customer-asset-module)
   - [4.10 Technician Leave Module](#410-technician-leave-module)
   - [4.11 Project Module](#411-project-module)
   - [4.12 Site / Property Module](#412-site--property-module)
   - [4.13 Supplier Module](#413-supplier-module)
5. [Payment Verification & Multi-Status Modules](#5-payment-verification--multi-status-modules)
6. [Export Automation & Full-Dataset Validation Modules (4 Suites)](#6-export-automation--full-dataset-validation-modules-4-suites)
   - [6.1 Customer Export](#61-customer-export)
   - [6.2 Quotation Export](#62-quotation-export)
   - [6.3 Invoice Export](#63-invoice-export)
   - [6.4 Payment Export](#64-payment-export)
   - [6.5 Shared Export, Parsing, RAG & AI Validation Services](#65-shared-export-parsing-rag--ai-validation-services)
7. [Info-Tech Accounting Cloud Integration Modules](#7-info-tech-accounting-cloud-integration-modules)
8. [Invoice Financial Calculation & $30 Adjustment Module](#8-invoice-financial-calculation--30-adjustment-module)
9. [Enterprise Security & Penetration Audit Module](#9-enterprise-security--penetration-audit-module)
10. [Master Unified Orchestration & Reporting Engine](#10-master-unified-orchestration--reporting-engine)
11. [TypeScript E2E & Windows Launcher Scripts](#11-typescript-e2e--windows-launcher-scripts)

---

## 1. Framework Architecture Overview

The repository follows a layered **Page Object Model (POM) + Service-Oriented QA Architecture**:

- **`config/`**: Environment URLs, admin/Info-Tech credentials, Playwright browser configuration, LLM provider settings (`gemini`, `azure`, `openai`), and extracted QA knowledge guides.
- **`pages/`**: Playwright Page Object classes encapsulating UI navigation, selectors, form filling, modal interactions, table scraping, and screenshot capture.
- **`services/`**: Business logic layer containing:
  - **Dataset Validators** (`*_validator.py`, `full_dataset_validator.py`) for API-to-Excel full reconciliation.
  - **AI / RAG Evaluators** (`*_rag_evaluator.py`, `rag_engine.py`, `llm_validator.py`) for synthetic Singapore test data generation, audit trail evaluation, and semantic export checking.
  - **Financial Calculation Engine** (`invoice_calculation_engine.py`) using `decimal.Decimal` arithmetic.
  - **HTML Visual Reporters** (`*_reporter.py`, `master_enterprise_reporter.py`, `master_export_reporter.py`, `generate_security_report.py`) generating self-contained Base64-embedded reports.
- **`tests/`**: Pytest suites organized by domain (`customer`, `product`, `service`, `part`, `quotation`, `invoice`, `payment`, `technician`, `asset`, `customer_asset`, `leave`, `project`, `site`, `supplier`, `infotech`, plus root export tests).
- **Root Runners (`run_*.py`, `*.bat`, `run_tests.ps1`)**: CLI orchestrators for single modules, grouped suites, dataset validation, and unified master cockpit compilation.

---

## 2. Configuration & Shared Test Fixtures

### `config/settings.py`
Central configuration loader backed by `python-dotenv` (`.env`):
- **Directories**: Auto-initializes `DOWNLOADS_DIR` (`downloads/`), `SCREENSHOTS_DIR` (`screenshots/`), `REPORTS_DIR` (`reports/`), `AUTH_STATE_PATH` (`auth_state.json`), and `INFOTECH_AUTH_STATE_PATH` (`infotech_auth_state.json`).
- **Happie FSM Endpoints**: `BASE_URL` (default `https://stg-happie.businessthrust.com`), `LOGIN_URL`, `EXPORT_HUB_URL`, `CUSTOMER_URL`, `SUPPLIER_URL`, `QUOTATION_URL`, `INVOICE_URL`, `PAYMENT_URL`.
- **Browser Settings**: `HEADLESS`, `BROWSER_VIEWPORT` (`1440x900`), `DEFAULT_TIMEOUT_MS` (`30000`), `EXPORT_WAIT_TIMEOUT_SEC` (`120`).
- **Remote Accounting & AI Providers**: `INFOTECH_URL` (`https://staging.infotech-accounting.com`), `INFOTECH_USER`, `INFOTECH_PASS`, `LLM_PROVIDER`, `GEMINI_API_KEY`, `LLM_MODEL_NAME`, `AZURE_OPENAI_*`, `OPENAI_API_KEY`.

### `config/infotech_qa_guide_extracted.txt`
Extracted 9-page Info-Tech Accounting Integration QA Guide used by `InfotechRAGEvaluator` as its grounding knowledge base for sync rules, status taxonomies, exclusion rules, and trigger events.

### `tests/conftest.py`
Pytest fixtures and failure hooks shared across tests:
- `browser_instance`: Session-scoped Chromium launcher.
- `authenticated_context`: Reuses or establishes Happie FSM session cookies (`auth_state.json`) via `LoginPage.login_if_needed()`.
- `authed_page`: Function-scoped Playwright page bound to `authenticated_context`.
- `infotech_authenticated_context` & `infotech_accounting_page`: Session fixtures for live Info-Tech Cloud Accounting UI verification (`infotech_auth_state.json`).
- `pytest_runtest_makereport`: Hook capturing failure screenshots into `screenshots/` whenever a test fails.

### `playwright.config.ts` & `package.json`
Node/TypeScript Playwright configuration targeting `./e2e` across Chromium, Firefox, and WebKit with trace collection on first retry.

---

## 3. Core Foundation Page Objects & Utilities

| Module File | Primary Class / Symbol | Responsibility |
| :--- | :--- | :--- |
| `pages/base_page.py` | `BasePage` | Core Playwright wrapper: `navigate_to`, `take_screenshot`, `safe_click`, `get_toast_message`, and `wait_for_seconds`. |
| `pages/login_page.py` | `LoginPage` | Handles Happie FSM authentication (`login_if_needed`, `perform_login`) and session persistence into `auth_state.json`. |
| `pages/export_hub_page.py` | `ExportHubPage` | Drives `/admin/export` (`navigate`, `refresh_list`, `wait_for_job_completion`, `download_exported_file`) to poll asynchronous export jobs and stream `.xlsx` files to `downloads/`. |

---

## 4. Core FSM Business CRUD Modules (13 Modules)

All 13 CRUD modules are orchestrated collectively by `run_all_crud.py` (`python run_all_crud.py` or `python run_all_crud.py --module <key>`).

### 4.1 Customer Module
- **Scope**: Company & Individual customer creation, Singapore UEN/Postal validation, multi-tab detail verification, billing/property address cascading, soft deactivation/reactivation, relational quotations/invoices visibility, and audit history.
- **Files**:
  - Test Suite: `tests/customer/test_customer_crud.py` (`TestCustomerLifecycle`, 13 tests)
  - Page Object: `pages/customer_crud_page.py` (`CustomerCRUDPage`)
  - Reporter: `services/customer_crud_reporter.py` (`CustomerCRUDReporter`) ➔ `reports/customer_crud_report.html`
  - RAG Evaluator: `services/customer_rag_evaluator.py` (`CustomerRAGEvaluator`)
  - Standalone Runner: `run_customer_tests.py` (CLI key in `run_all_crud.py`: `customer`)
- **Test Coverage (`tc01`–`tc13`)**:
  - `tc01`–`tc03`: Create, read/verify, and update Company customer.
  - `tc04`–`tc06`: Create, read/verify, and update Individual customer.
  - `tc07`: Negative mandatory field validation.
  - `tc08`: Search and status filters.
  - `tc09`–`tc10`: Soft deactivate and reactivate lifecycle.
  - `tc11`–`tc12`: Relational Quotations/Invoices binding and address cascading.
  - `tc13`: Audit trail history verification.

### 4.2 Product Module
- **Scope**: Physical product catalog lifecycle, mandatory field validation, Singapore anchor product creation, pricing & inventory sub-tabs, profile updates, deactivation/reactivation, and audit trail.
- **Files**:
  - Test Suite: `tests/product/test_product_crud.py` (`TestProductLifecycle`, 10 tests)
  - Page Object: `pages/product_crud_page.py` (`ProductCRUDPage`)
  - Reporter: `services/product_reporter.py` (`ProductReporter`) ➔ `reports/product_crud_report.html`
  - Standalone Runner: `run_product_tests.py` (CLI key in `run_all_crud.py`: `product`)
- **Test Coverage (`tc01`–`tc10`)**:
  - `tc01`: Table readiness & headers.
  - `tc02`: Negative mandatory field validation.
  - `tc03`–`tc05`: Create Singapore anchor product, search fidelity, 360 detail & sub-tabs.
  - `tc06`: Pricing & inventory verification.
  - `tc07`–`tc09`: Update profile, deactivate, reactivate & audit trail.
  - `tc10`: Executive HTML report generation.

### 4.3 Service Module
- **Scope**: Billable service items, base rate configuration, Singapore tax handling, search fidelity, status toggles, and audit history.
- **Files**:
  - Test Suite: `tests/service/test_service_crud.py` (`TestServiceLifecycle`, 10 tests)
  - Page Object: `pages/service_crud_page.py` (`ServiceCRUDPage`)
  - Reporter: `services/service_reporter.py` (`ServiceReporter`) ➔ `reports/service_crud_report.html`
  - Standalone Runner: `run_service_tests.py` (CLI key in `run_all_crud.py`: `service`)
- **Test Coverage (`tc01`–`tc10`)**: Table readiness, negative validation, anchor service creation, listing search fidelity, detail & sub-tabs, deactivation, reactivation, profile update, audit trail, executive report generation.

### 4.4 Spare Part Module
- **Scope**: Spare parts catalog, purchase cost & selling price tracking, search fidelity, status inactivation/reactivation, and audit history.
- **Files**:
  - Test Suite: `tests/part/test_part_crud.py` (`TestPartLifecycle`, 10 tests)
  - Page Object: `pages/part_crud_page.py` (`PartCRUDPage`)
  - Reporter: `services/part_reporter.py` (`PartReporter`) ➔ `reports/part_crud_report.html`
  - Standalone Runner: `run_part_tests.py` (CLI key in `run_all_crud.py`: `part`)
- **Test Coverage (`tc01`–`tc10`)**: Table readiness, mandatory validation, Singapore anchor part creation, search fidelity, detail/sub-tabs, deactivation, reactivation, profile update, history/audit trail, executive report generation.

### 4.5 Quotation Module
- **Scope**: Commercial quotation creation, updates, multi-status progression (`Draft -> Sent -> Accepted` and `Rejected`), status filter queries, relational customer & invoice bindings, and audit trail.
- **Files**:
  - Test Suite: `tests/quotation/test_quotation_crud.py` (`TestQuotationLifecycle`, 10 tests)
  - Page Object: `pages/quotation_crud_page.py` (`QuotationCRUDPage`)
  - Reporter: `services/quotation_crud_reporter.py` (`QuotationCRUDReporter`) ➔ `reports/quotation_crud_report.html`
  - RAG Evaluator: `services/quotation_rag_evaluator.py` (`QuotationRAGEvaluator`)
  - Standalone Runner: `run_quotation_tests.py` (CLI key in `run_all_crud.py`: `quotation`)
- **Test Coverage (`tc01`–`tc10`)**:
  - `tc01`–`tc03`: Create, read/verify, and update primary quotation.
  - `tc04`–`tc05`: Transition `Draft -> Sent` and `Sent -> Accepted`.
  - `tc06`: Create secondary quotation and transition to `Rejected`.
  - `tc07`–`tc10`: Search & status filters, customer quotation relational binding, line items & invoices sub-tabs, audit trail history.

### 4.6 Invoice Module
- **Scope**: End-to-end commercial invoicing workflow from accepted quotation and direct multi-item/multi-category invoice creation, multi-phase payment settlement (`Partial -> Full -> Overpayment`), credit note & inventory return, relational customer checks, and visual reporting.
- **Files**:
  - Test Suite: `tests/invoice/test_invoice_crud.py` (`TestInvoiceLifecycle`, 11 tests)
  - Page Object: `pages/invoice_crud_page.py` (`InvoiceCRUDPage`)
  - Reporter: `services/invoice_crud_reporter.py` (`InvoiceCRUDReporter`) ➔ `reports/invoice_crud_report.html`
  - RAG Evaluator: `services/invoice_rag_evaluator.py` (`InvoiceRAGEvaluator`)
  - Standalone Runner: `run_invoice_tests.py` (CLI key in `run_all_crud.py`: `invoice`)
- **Test Coverage (`tc01`–`tc11`)**:
  - `tc01`–`tc03`: Create anchor customer/quotation, accept quotation, generate invoice.
  - `tc04`–`tc07`: Record partial payment, verify Payments sub-tab, record full payment, record overpayment.
  - `tc08`: Create credit note and return inventory.
  - `tc09`–`tc10`: Customer relational binding verification, audit trail & report generation.
  - `tc11`: Direct multi-item, multi-category synced invoice creation.

### 4.7 Field Technician Module
- **Scope**: Field personnel creation, mandatory validation enforcement, relational listing search, 360-detail view navigation, profile edits, activation status lifecycle, and audit history.
- **Files**:
  - Test Suite: `tests/technician/test_technician_crud.py` (`TestTechnicianLifecycle`, 10 tests)
  - Page Object: `pages/technician_crud_page.py` (`TechnicianCRUDPage`)
  - Reporter: `services/technician_reporter.py` (`TechnicianReporter`) ➔ `reports/technician_crud_report.html`
  - Standalone Runner: `run_technician_tests.py` (CLI key in `run_all_crud.py`: `technician`)
- **Test Coverage (`tc01`–`tc10`)**: Table readiness, negative validation, anchor technician creation, search & relational fidelity, 360 detail tabs, profile update, deactivate, reactivate, history audit trail, executive report generation.

### 4.8 Company Own Asset Module
- **Scope**: Internal company equipment/fleet registry, serial/barcode tracking, mandatory field validation, profile updates, status lifecycle, audit trail, and executive reporting.
- **Files**:
  - Test Suite: `tests/asset/test_asset_crud.py` (`TestAssetLifecycle`, 10 tests)
  - Page Object: `pages/asset_crud_page.py` (`AssetCRUDPage`)
  - Reporter: `services/asset_reporter.py` (`AssetReporter`) ➔ `reports/asset_crud_report.html`
  - Standalone Runner: `run_asset_tests.py` (CLI key in `run_all_crud.py`: `asset`)
- **Test Coverage (`tc01`–`tc10`)**: Table readiness, mandatory validation, anchor asset creation, listing search fidelity, detail & sub-tabs, deactivation, reactivation, profile update, history audit, executive report generation.

### 4.9 Customer Asset Module
- **Scope**: Installed client equipment linked to customers/sites, warranty & serial tracking, cross-module customer detail asset visibility, profile updates, status transitions, and history auditing.
- **Files**:
  - Test Suite: `tests/customer_asset/test_customer_asset_crud.py` (`TestCustomerAssetLifecycle`, 11 tests)
  - Page Object: `pages/customer_asset_crud_page.py` (`CustomerAssetCRUDPage`)
  - Reporter: `services/customer_asset_reporter.py` (`CustomerAssetReporter`) ➔ `reports/customer_asset_crud_report.html`
  - Standalone Runner: `run_customer_asset_tests.py` (CLI key in `run_all_crud.py`: `customer_asset`)
- **Test Coverage (`tc01`–`tc11`)**: `tc01`–`tc05` CRUD & detail tabs, `tc06` customer detail asset visibility, `tc07`–`tc10` deactivation, reactivation, update, and history audit, `tc11` executive report generation.

### 4.10 Technician Leave Module
- **Scope**: Staff leave drawer creation, save-button negative validation, column search fidelity, 360-detail view, analytics & quota verification, leave approval transition, query filters, and audit trail.
- **Files**:
  - Test Suite: `tests/leave/test_leave_crud.py` (`TestLeaveLifecycle`, 10 tests)
  - Page Object: `pages/leave_crud_page.py` (`LeaveCRUDPage`)
  - Reporter: `services/leave_reporter.py` (`LeaveReporter`) ➔ `reports/leave_crud_report.html`
  - Standalone Runner: `run_leave_tests.py` (CLI key in `run_all_crud.py`: `leave`)
- **Test Coverage (`tc01`–`tc10`)**: Table readiness, save-disabled validation, new leave application, listing search, 360 detail & tabs, leave analytics & quota verification, approve leave status transition, query filter sync, audit trail, executive report generation.

### 4.11 Project Module
- **Scope**: Commercial project creation linked to customer & property modal selection, particulars updates, and multi-stage status progression (`Not Started -> In Progress -> On Hold -> Finished`) with hold remarks and audit trail.
- **Files**:
  - Test Suite: `tests/project/test_project_crud.py` (`TestProjectLifecycle`, 10 tests)
  - Page Object: `pages/project_crud_page.py` (`ProjectCRUDPage`)
  - Reporter: `services/project_crud_reporter.py` (`ProjectCRUDReporter`) ➔ `reports/project_crud_report.html`
  - RAG Evaluator: `services/project_rag_evaluator.py` (`ProjectRAGEvaluator`)
  - Standalone Runner: `run_project_tests.py` (CLI key in `run_all_crud.py`: `project`)
- **Test Coverage (`tc01`–`tc10`)**: Customer/property setup, create modal workflow, commercial project creation, detail verification, particulars update, 3 status transitions (`Not Started -> In Progress -> On Hold -> Finished`), audit trail, list search & report generation.

### 4.12 Site / Property Module
- **Scope**: Multi-site branch/facility management under customer profiles, primary and secondary site CRUD, search/filtering, relational customer site binding, visits sub-tab, and audit trail.
- **Files**:
  - Test Suite: `tests/site/test_site_crud.py` (`TestSiteLifecycle`, 10 tests)
  - Page Object: `pages/site_crud_page.py` (`SiteCRUDPage`)
  - Reporter: `services/site_crud_reporter.py` (`SiteCRUDReporter`) ➔ `reports/site_crud_report.html`
  - RAG Evaluator: `services/site_rag_evaluator.py` (`SiteRAGEvaluator`)
  - Standalone Runner: `run_site_tests.py` (CLI key in `run_all_crud.py`: `site`)
- **Test Coverage (`tc01`–`tc10`)**: Primary site CRUD (`tc01`–`tc03`), secondary site CRUD (`tc04`–`tc06`), search & filters (`tc07`), customer sites relational binding (`tc08`), visits sub-tab (`tc09`), audit trail history (`tc10`).

### 4.13 Supplier Module
- **Scope**: Vendor directory management, primary and secondary supplier CRUD, Singapore postal/tax IDs, negative validation, soft deactivation/reactivation, relational products linkage, address cascading, and audit trail.
- **Files**:
  - Test Suite: `tests/supplier/test_supplier_crud.py` (`TestSupplierLifecycle`, 13 tests)
  - Page Object: `pages/supplier_crud_page.py` (`SupplierCRUDPage`)
  - Reporter: `services/supplier_crud_reporter.py` (`SupplierCRUDReporter`) ➔ `reports/supplier_crud_report.html`
  - RAG Evaluator: `services/supplier_rag_evaluator.py` (`SupplierRAGEvaluator`)
  - Standalone Runner: `run_supplier_tests.py` (CLI key in `run_all_crud.py`: `supplier`)
- **Test Coverage (`tc01`–`tc13`)**: Primary & secondary supplier CRUD (`tc01`–`tc06`), negative validation (`tc07`), search & filters (`tc08`), deactivate/reactivate (`tc09`–`tc10`), relational products (`tc11`), address cascading (`tc12`), audit trail (`tc13`).

---

## 5. Payment Verification & Multi-Status Modules

Two dedicated verification suites validate the Sales > Payment ledger and cross-module visibility outside the 13-suite CRUD runner:

### 5.1 Payment Verification Suite
- **Test Suite**: `tests/payment/test_payment_verification.py` (`TestPaymentVerification`, 8 tests)
- **Page Object**: `pages/payment_crud_page.py` (`PaymentCRUDPage`)
- **Reporter**: `services/payment_reporter.py` (`PaymentReporter`) ➔ `reports/payment_verification_report.html`
- **Runner**: `run_payment_tests.py`
- **Coverage**: Table headers, invoice payment records presence, multi-phase payment modes/amounts, barcode search, payment detail 360 fidelity, source invoice relational hyperlink, transaction reference & notes, report generation.

### 5.2 Multi-Status Payment Visibility Suite
- **Test Suite**: `tests/payment/test_payment_multi_status_visibility.py` (`TestPaymentMultiStatusVisibility`, 9 tests)
- **Reporter**: `services/payment_status_reporter.py` (`PaymentStatusReporter`) ➔ `reports/payment_multi_status_report.html`
- **Runner**: `run_payment_multi_status_tests.py`
- **Coverage**: Cross-module payment visibility & reconciliation across `PARTIALLY PAID` ($96.00 Cash), `PAID` ($144.00 Bank Transfer), and `OVERPAYMENT` ($50.00 Surplus) states, plus detail page verification for each status.

---

## 6. Export Automation & Full-Dataset Validation Modules (4 Suites)

Orchestrated collectively by `run_all_exports.py` (`python run_all_exports.py`, or with `--include-infotech`, `--module`, `--open`). Produces per-module HTML + JSON reports and compiles the consolidated `reports/all_exports_master_report.html`.

### 6.1 Customer Export
- **Test Suite**: `tests/customer/test_customer_export.py` (`test_customer_export_end_to_end`)
- **Page Object**: `pages/customer_page.py` (`CustomerPage`) — navigates `/admin/customer?status=all`, scrapes UI headers/rows, opens Export modal, selects "This Year", triggers export.
- **Validator**: `services/full_dataset_validator.py` (`FullDatasetValidator`) — paginates live system customer API (with retry protection) and reconciles all 18 exported Excel columns across 6,200+ rows.
- **Standalone Validator Runner**: `run_customer_validation.py` (and backwards-compatible alias `run_full_validation.py`).
- **Outputs**: `reports/customer_export_report.html`, `reports/customer_export_validation_report.json` (plus legacy/alternate JSONs).

### 6.2 Quotation Export
- **Test Suite**: `tests/test_quotation_export.py` (`test_quotation_export_end_to_end`)
- **Page Object**: `pages/quotation_page.py` (`QuotationPage`) — navigates `/admin/quotation?status=all`, scrapes columns, triggers "This Year" export.
- **Validator**: `services/quotation_validator.py` (`QuotationValidator`) — paginates quotation API and audits 37 columns including amounts, discounts, Singapore GST, terms, and status taxonomy.
- **Standalone Validator Runner**: `run_quotation_validation.py`
- **Outputs**: `reports/quotation_export_report.html`, `reports/quotation_export_validation_report.json`.

### 6.3 Invoice Export
- **Test Suite**: `tests/test_invoice_export.py` (`test_invoice_export_end_to_end`)
- **Page Object**: `pages/invoice_page.py` (`InvoicePage`) — navigates `/admin/invoice?status=all`, triggers export.
- **Validator**: `services/invoice_validator.py` (`InvoiceValidator`) — reconciles 45 commercial invoice columns including subtotals, GST, adjustments, paid/balance amounts, and payment terms.
- **Standalone Validator Runner**: `run_invoice_validation.py`
- **Outputs**: `reports/invoice_export_report.html`, `reports/invoice_export_validation_report.json`.

### 6.4 Payment Export
- **Test Suite**: `tests/test_payment_export.py` (`test_payment_export_end_to_end`)
- **Page Object**: `pages/payment_page.py` (`PaymentPage`) — navigates `/admin/payment?status=all`, triggers export.
- **Validator**: `services/payment_validator.py` (`PaymentValidator`) — audits 15 reconciliation ledger columns (`Payment #`, `Payment Date`, `Invoice #`, `Payment Mode`, `Amount Received`, `Created`, bank/card references, notes) with `d/m/Y` & timestamp normalization.
- **Standalone Validator Runner**: `run_payment_validation.py`
- **Outputs**: `reports/payment_export_report.html`, `reports/payment_export_validation_report.json`.

### 6.5 Shared Export, Parsing, RAG & AI Validation Services
- `services/file_parser.py` (`FileParser`): Parses downloaded `.xlsx` (`parse_excel`) and `.csv` (`parse_csv`) files via `pandas` / `openpyxl` into normalized headers and record dicts.
- `services/rag_engine.py` (`ExportRAGEngine`): Indexes parsed Excel rows for targeted keyword/ground-truth retrieval (`retrieve_by_query`, `retrieve_ground_truth_matches`, `build_llm_context`) without exceeding LLM token limits.
- `services/llm_validator.py` (`LLMValidator`): Evaluates export schema conformance and row fidelity via Google Gemini, Azure OpenAI, or OpenAI, with automatic fallback to `_deterministic_validation` when no API key is configured.
- `services/html_reporter.py` (`HTMLReporter`): Renders searchable, paginated, cell-diff-highlighted HTML reports with Base64 UI/download screenshots.
- `services/master_export_reporter.py` (`generate_master_export_dashboard`): Aggregates all 4 export JSON validation metrics and embeds tabbed sub-reports into `reports/all_exports_master_report.html`.

---

## 7. Info-Tech Accounting Cloud Integration Modules

Deep one-way cloud accounting integration suite verifying Happie FSM ↔ Info-Tech Accounting APIs, OAuth gateway, UI badges, contact/item/invoice/payment sync, and defect regressions.

### 7.1 Test Suites
| Suite File | Class / Scope | Test Count | Focus |
| :--- | :--- | :---: | :--- |
| `tests/infotech/test_infotech_integration.py` | `TestInfoTechIntegration` | 317 test funcs | Gateway status, `/admin/setting?tab=integration`, OAuth URL & callback, `/admin/infotech/logs`, invoice/payment/credit-note sync matrices, item exclusion rules, bulk/manual sync UI, live Info-Tech verification. |
| `tests/infotech/test_infotech_customer_contacts_sync_matrix.py` | `TestInfoTechCustomerContactsSyncMatrix` | 40 test funcs + fixture | Company & Individual CRUD sync to Info-Tech `/contact/contactview` (`CreateUpdateContacts`), `infotech_id` retention, UEN/phone formatting, contact person cascade, prerequisite invoice cascade. |
| `tests/infotech/test_infotech_items_sync_matrix.py` | `TestInfoTechItemsSyncMatrix` | 40 test funcs + fixture | Product, Service, and Spare Part CRUD & sync to `/inventory/item/itemview`, GL account defaults, 15-field schema parity, deactivate/reactivate parity, mandatory sync gates. |
| `tests/infotech/test_infotech_workflows.py` | `TestInfoTechGuideWorkflows` | 12 test funcs | 8-stage sync architecture (`gw01`), module sync status taxonomy (`gw02`), mixed-item exclusion & calculation (`gw03`–`gw04`), 9 trigger events (`gw05`), QA Guide flows TC1–TC7 (`gw06`–`gw12`). |
| `tests/infotech/test_infotech_defects.py` | `TestInfoTechDefectReproduction` | 6 test funcs | Targeted defect reproduction & fix regression tests (`bug001`–`bug006`): false-positive product sync, log conflation, duplicate ItemCode, OAuth consent validation, direct invoice 500 crash, settled invoice status rejection. |

### 7.2 Page Objects, Services & Runner
- `pages/infotech_page.py` (`InfoTechPage`): Drives Happie FSM Info-Tech pages (`navigate_logs`, `navigate_settings_integrations`, `get_connection_status`, `click_connect_infotech`, `get_logs_table_info`, `trigger_invoice_manual_sync`).
- `pages/infotech_accounting_page.py` (`InfoTechAccountingPage`): Drives live Info-Tech Accounting portal (`ensure_authenticated`, `login`, `navigate_invoices`, `find_invoice_by_reference`, `get_invoice_details`, `navigate_contacts`, `find_customer_by_name`).
- `services/infotech_rag_evaluator.py` (`InfotechRAGEvaluator`): Loads `config/infotech_qa_guide_extracted.txt` and validates status mappings (`STATUS_MAPPING_RULES`), accepted/excluded item types (`ACCEPTED_ITEM_TYPES`, `EXCLUDED_ITEM_TYPES`), sync logs, and trigger events using Gemini or deterministic fallback.
- `services/infotech_reporter.py` (`InfoTechReporter`): Compiles the 505-scenario model-by-model visual report (`reports/infotech_report.html` & `reports/infotech_master_report_latest.html`) including customer 18-point parity matrix, item 15-field comparison gallery, defect playbook (BUG-INFOTECH-001 to 007), and Base64 lightbox proofs.
- `run_infotech_tests.py`: Executes pytest across integration, security, defects, and workflows suites and builds the Info-Tech HTML report (supports `--report-only` and `--open`).

---

## 8. Invoice Financial Calculation & $30 Adjustment Module

Penny-accurate `Decimal` arithmetic auditing for line totals, Singapore 9% GST, status mutability, anti-tampering guards, and Info-Tech adjustment line synthesis.

- **Test Suite**: `tests/invoice/test_invoice_calculation_matrix.py` (67 test methods across line items, GST 9% IRAS rounding boundaries, +/- adjustments, status lifecycle mutations, bug/security guards, and Info-Tech 3rd `"Adjustment"` line item synthesis).
- **Engine**: `services/invoice_calculation_engine.py` (`InvoiceCalculationEngine`, `TaxRegime`, `DiscountType`, `InvoiceStatus`, `to_decimal`, `round_currency`).
- **Reporter**: `services/invoice_calculation_reporter.py` (`generate_invoice_calculation_report`) ➔ `reports/invoice_calculation_report.html`.
- **Runner**: `run_invoice_calculation_tests.py` (supports `--open`).
- **Key Categories Covered (TC01–TC67)**:
  1. **Line Items & Discounts (TC01–TC10)**: Integer/fractional qty, micro-cent precision, complimentary $0 lines, line/document percentage & fixed discounts, exclusion of Header/Note/Asset lines.
  2. **Singapore GST 9% (TC11–TC20)**: Tax-exclusive vs. tax-inclusive derivation, IRAS half-up/down rounding (`0.9351 -> $0.94`, `0.9342 -> $0.93`), zero-rated/exempt supplies, post-discount GST rule, $0.01 threshold.
  3. **Adjustments `+ / -` (TC21–TC30)**: Surcharges, courtesy concessions, cash rounding, negative underflow rejection, compound discount + tax + adjustment stack.
  4. **Status Lifecycle (TC31–TC40)**: Balance due across `DRAFT`, `SENT`, `PARTIALLY PAID`, `PAID`, `OVERPAYMENT`, `CREDIT NOTE APPLIED`, `BAD DEBT`, `CANCELLED`, and illegal `PAID -> DRAFT` reversion lock.
  5. **Bug Prevention & Security (TC41–TC57)**: IEEE-754 float drift defense, salami-slicing defense, negative qty/cost/payment/credit rejection, discount overflow guards, $999,999,999.99 enterprise scale test.
  6. **Info-Tech $30 Adjustment Synthesis (TC58–TC67)**: Validates developer's synthetic 3rd line `"Adjustment"` ($30.00 @ 0% tax `"ZR"`), ensuring Info-Tech subtotal (`$3,030.00`) + 9% GST (`$270.00`) = `$3,300.00` matching Happie FSM without diluting GST.

---

## 9. Enterprise Security & Penetration Audit Module

API contract validation and OWASP penetration tests targeting Happie FSM ↔ Info-Tech integration endpoints and financial state machines.

- **Test Suite**: `tests/infotech/test_infotech_security.py` (`TestInfoTechSecurityContracts`, 22 test methods; integrated into `run_all_exports.py --include-infotech` and `run_infotech_tests.py`):
  - **API Contracts (`sec01`–`sec05`)**: Post Customer, Item, Invoice, Receive Money, and Sales Credit Notes schemas.
  - **Precision & Rejection Boundaries (`sec06`–`sec08`)**: Parameterized quantity/price precision, Singapore 9% GST rounding, zero/negative value rejection.
  - **Injection & Sanitization (`sec09`)**: Parameterized SQL Injection (`DROP TABLE`, `' OR '1'='1`, `UNION SELECT`), XSS (`<script>`, `onerror`, polyglot SVG), special quotes, and multi-byte UTF-8 emojis.
  - **Authentication & Authorization (`sec10`, `sec10_b`, `sec11`, `sec18`)**: Invalid/missing bearer token rejection, missing auth middleware audit, multi-tenant org scoping, BOLA/IDOR cross-tenant invoice transaction mapping.
  - **Financial Abuse & Leakage (`sec12`–`sec17`, `sec19`–`sec21`)**: Sync log credential & bank account leakage audits, invoice sync idempotency, negative payment anti-siphoning, double-spending duplicate references, overpayment `ReceiveType` transitions, currency arbitrage/exchange rate tampering, salami-slicing precision, financial audit log immutability.
- **Reporter**: `services/generate_security_report.py` (`build_security_html_report`, `image_to_compressed_base64`) ➔ `reports/infotech_security_audit_report.html` (and `reports/security_test_report.html`).

---

## 10. Master Unified Orchestration & Reporting Engine

### `services/master_enterprise_reporter.py` (`MasterEnterpriseReporter`)
Compiles the **Two-Tier Unified Master QA Cockpit** (`reports/master_enterprise_report.html` and `reports/master_report.html`):
- **Tier 1 (Sticky Functional Navbar)**:
  1. 🛠️ `CRUD Testing` (13 Business Models)
  2. 📊 `Export Testing` (All-Exports Master + 4 Dataset Suites)
  3. ⚡ `Info-Tech Integration` (8 Scoped Sync Models, 505 Scenarios)
  4. 🧮 `Invoice Calculations` (Full Matrix + 4 Deep-Dive Filters, 67 Tests)
  5. 🛡️ `Security Penetration` (Master Audit + 4 Security Scopes, 21 Audits)
  6. 🐛 `Defect Playbook` (BUG-001 through BUG-007)
- **Tier 2 (Context-Aware Model Sub-Navbar)**: Dynamically swaps model tabs per selected category, loads target reports inside an interactive iframe with URL hash deep-linking (`#<category>/<model>`), Reload, Pop Out, and Open Full Page controls.

### CLI Orchestrators
- `run_master_report.py`: Builds `reports/master_enterprise_report.html`, copies to `reports/master_report.html`, and launches in default browser with `--open`.
- `run_all_crud.py`: Runs all 13 CRUD suites (or subsets via `--module`, `--list`, `--collect-only`, `-x`, `-k`).
- `run_all_exports.py`: Runs all 4 Export suites (+ `--include-infotech`), builds `all_exports_master_report.html`, and optionally opens via `--open`.

---

## 11. TypeScript E2E & Windows Launcher Scripts

- **TypeScript Specs (`e2e/`)**:
  - `e2e/example.spec.ts`: Sample Playwright TypeScript specs.
  - `e2e/test-1.spec.ts`: Recorded placeholder Playwright TypeScript spec.
- **PowerShell & Batch Launchers**:
  - `run_tests.ps1`: Refreshes PATH for Scoop Python and routes `-Module` (`customer`, `customer-crud`, `supplier`, `site`, `quotation`, `quotation-crud`, `invoice`, `invoice-crud`, `project`, `payment`, `export`, `all`) to pytest or module runners with `--html=reports/pytest_report.html`.
  - `run_crud.bat`: Runs `python run_all_crud.py`.
  - `run_exports.bat`: Runs `python run_all_exports.py --open`.
  - `run_infotech.bat`: Runs `python run_infotech_tests.py --open`.
  - `run_invoice_calc.bat`: Runs `python run_invoice_calculation_tests.py --open`.
  - `run_master_report.bat`: Runs `python run_master_report.py --open`.
  - `open_report.bat`: Directly opens `reports/infotech_report.html`.
