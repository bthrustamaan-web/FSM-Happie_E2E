# Happie FSM — Module-by-Module Explanation Guide

A clean, business-focused explanation of **every functional module** in the Happie FSM platform and its automated quality assurance coverage.

---

## Module Overview Summary

| # | Module Name | Core Business Purpose | Key Lifecycle / Capabilities |
| :-: | :--- | :--- | :--- |
| 1 | **Customer** | Manage Company & Individual clients | Create, Update, UEN/Postal rules, Contact Persons, Billing/Shipping Address cascade, Deactivate/Reactivate |
| 2 | **Site / Property** | Manage customer branches & service locations | Multi-site assignment per customer, Primary/Secondary sites, Visit tracking, Audit history |
| 3 | **Supplier** | Manage external vendors & procurement sources | Vendor profiles, Tax/Postal IDs, Relational Product links, Address cascading, Soft Deactivate/Reactivate |
| 4 | **Product** | Manage physical inventory & sellable goods | SKUs/Barcodes, Cost & Selling prices, Stock ledgers, Sub-tabs, Status lifecycle |
| 5 | **Service** | Manage billable labor & maintenance services | Service catalog, Hourly/Base rates, Singapore tax handling, Search & Status toggles |
| 6 | **Spare Part** | Manage replacement components & repair parts | Part catalog, Cost/Margin setup, Inventory tracking, Inactivation/Reactivation |
| 7 | **Field Technician** | Manage field engineers & dispatch staff | Profiles, Contact details, 360-degree view, Activation status, Audit logs |
| 8 | **Company Own Asset** | Track internal company tools & fleet equipment | Internal asset registry, Serial/Barcode tracking, Status deactivation/reactivation |
| 9 | **Customer Asset** | Track equipment installed at customer sites | Client machinery registry, Warranty tracking, Cross-visibility in Customer Detail view |
| 10 | **Technician Leave** | Manage staff leave requests & quotas | Leave drawer submission, Quota analytics, Manager approval workflow, Status filtering |
| 11 | **Project** | Manage commercial contracts & multi-stage jobs | Customer/Site modal linking, Workflow stages (`Not Started` ➔ `In Progress` ➔ `On Hold` ➔ `Finished`) |
| 12 | **Quotation** | Manage sales proposals & price quotes | Multi-item quotes, Discounts, Status flow (`Draft` ➔ `Sent` ➔ `Accepted` / `Rejected`), Invoice unlock |
| 13 | **Invoice & Credit Note** | Manage commercial billing, tax & returns | Quote-to-Invoice & Direct Invoices, GST 9%, `$30` Adjustment, Partial/Full/Overpayment, Credit Notes |
| 14 | **Payment** | Track receipts & customer balance settlements | Multi-mode payments (Cash, Bank Transfer, Cheque, PayNow), Partial/Paid/Overpayment tracking |
| 15 | **Data Export** | Bulk export CRM & financial data to Excel | Async Export Hub downloads & row-by-row column validation across Customer, Quotation, Invoice, Payment |
| 16 | **Info-Tech Accounting** | One-way sync to Info-Tech Cloud Accounting | OAuth connection, Contacts, Items, Invoices, Payments, Credit Notes, `[Op]` & `[Cr]` ledger accuracy |
| 17 | **Security & Audit** | Protect financial data & API access | SQLi/XSS defense, Multi-tenant isolation, BOLA/IDOR guards, Auth token validation, Immutable audit logs |

---

## 1. Customer Module

### What This Module Does
The **Customer** module is the central CRM directory for storing both **Company (Corporate)** and **Individual (Residential)** client records. Every commercial workflow—sites, assets, quotations, projects, invoices, and payments—links back to a Customer record.

### Key Features & Workflows Covered
- **Customer Types**: Supports both Corporate entities (with Singapore ACRA UEN, company email, website, and contact persons) and Individual clients (with salutation, name, mobile, and email).
- **Multi-Tab Address Management**: Captures **Property Address** and **Billing Address** (including the *"Same as Address"* cascade option, unit number, street, Singapore 6-digit postal code, and remarks).
- **Mandatory Field Enforcement**: Prevents saving incomplete records until required fields are filled.
- **Search & Filtering**: Searches customers across the listing table and verifies column fidelity.
- **Activation Lifecycle**: Supports soft **Deactivation** (hiding inactive customers from new transactions) and **Reactivation**.
- **Relational Visibility**: Displays linked **Quotations**, **Invoices**, **Contact Persons**, and **Audit History** inside the Customer 360-degree view.

---

## 2. Site / Property Module

### What This Module Does
The **Site (Property)** module tracks the physical service locations and branch facilities belonging to a Customer. A single company customer can have multiple service sites.

### Key Features & Workflows Covered
- **Multi-Site Creation**: Adds primary and secondary properties directly under a Customer profile.
- **Location Particulars**: Stores site name, street address, unit number, postal code, and contact details.
- **Search & Status Filtering**: Locates sites from the main listing and filters active/inactive locations.
- **Relational Cascading**: Verifies that created sites automatically appear under the parent Customer's Sites tab and link to the **Visits** sub-tab.
- **Audit Trail**: Logs creation and modification events in the site history tab.

---

## 3. Supplier Module

### What This Module Does
The **Supplier** module maintains the vendor and procurement partner directory used to source inventory products and spare parts.

### Key Features & Workflows Covered
- **Vendor Profiles**: Creates and updates primary and secondary supplier accounts with Singapore postal codes, tax IDs, and contact information.
- **Validation Guardrails**: Enforces mandatory vendor fields before allowing submission.
- **Search & Filtering**: Validates search accuracy and status filters in the supplier table.
- **Activation Lifecycle**: Supports soft deactivation and reactivation of suppliers.
- **Relational Links & Address Cascade**: Verifies linked supplied products (`Products` tab), address propagation, and audit trail logs.

---

## 4. Product Module

### What This Module Does
The **Product** module manages physical goods and equipment sold to customers or used in field jobs.

### Key Features & Workflows Covered
- **Product Catalog Setup**: Captures SKU/barcode, product name, selling price, purchase cost, tax rules, and inventory tracking attributes.
- **Validation Checks**: Blocks creation when mandatory fields are missing.
- **Pricing & Inventory Verification**: Confirms selling/cost figures and inventory ledger tabs inside the 360-degree detail view.
- **Search & Lifecycle**: Searches products by barcode/name, edits profiles, and toggles Active/Inactive status with full audit logging.

---

## 5. Service Module

### What This Module Does
The **Service** module defines non-inventory billable services such as technician labor, maintenance visits, inspection packages, and installation charges.

### Key Features & Workflows Covered
- **Service Definitions**: Stores service code, title, base selling rate, tax setting, and descriptions.
- **Negative Validation**: Ensures mandatory inputs are enforced on the creation form.
- **Detail & Sub-Tab Navigation**: Inspects overview tabs, updates service rates/details, and verifies search fidelity.
- **Status & Audit Trail**: Deactivates and reactivates services while preserving change history.

---

## 6. Spare Part Module

### What This Module Does
The **Spare Part** module tracks replacement components and repair consumables stocked for equipment servicing.

### Key Features & Workflows Covered
- **Part Registration**: Creates spare part items with part code, selling price, purchase cost, and description.
- **Validation & Search**: Confirms mandatory field rules and listing table search accuracy.
- **Profile Edits & Lifecycle**: Updates part details, toggles Inactive/Active status, and checks audit trail records.

---

## 7. Field Technician Module

### What This Module Does
The **Field Technician** module manages field engineering staff profiles responsible for executing on-site jobs, installations, and repairs.

### Key Features & Workflows Covered
- **Technician Onboarding**: Captures technician identity, contact information, and operational particulars.
- **Mandatory Validation**: Prevents saving invalid or empty technician profiles.
- **360-Degree Detail View**: Navigates detail sub-tabs, updates profile fields, and verifies search results.
- **Status Lifecycle & History**: Deactivates and reactivates technician accounts and audits profile change logs.

---

## 8. Company Own Asset Module

### What This Module Does
The **Company Own Asset** module tracks internal equipment, tools, and fleet assets owned by the organization.

### Key Features & Workflows Covered
- **Internal Registry**: Records company equipment with serial/barcode identifiers and Singapore operational details.
- **Validation & Search**: Enforces mandatory fields and confirms listing table search accuracy.
- **Detail Navigation & Lifecycle**: Inspects asset sub-tabs, edits asset profiles, toggles Active/Inactive states, and verifies audit history.

---

## 9. Customer Asset Module

### What This Module Does
The **Customer Asset** module tracks machinery and equipment installed at a client's premises (for example, HVAC chillers or industrial units covered under maintenance).

### Key Features & Workflows Covered
- **Installed Base Tracking**: Links equipment records directly to a Customer and Site with serial/model and warranty information.
- **Cross-Module Visibility**: Verifies that each Customer Asset appears inside the parent **Customer Detail** view.
- **Full CRUD & Lifecycle**: Covers validation, search fidelity, detail sub-tabs, profile editing, deactivation/reactivation, and history logs.

---

## 10. Technician Leave Module

### What This Module Does
The **Technician Leave** module handles staff time-off applications, leave balance quotas, and manager approval workflows.

### Key Features & Workflows Covered
- **Drawer-Based Leave Application**: Opens the leave creation drawer, validates that the Save button stays disabled until valid dates/fields are entered, and submits new leave requests.
- **Leave Analytics & Quota Verification**: Checks calculated leave balances and quota counters.
- **Approval Workflow**: Transitions submitted leave applications to **Approved** status.
- **Search, Filters & Audit Trail**: Validates column search fidelity, URL query filter synchronization, 360-degree detail tabs, and history logs.

---

## 11. Project Module

### What This Module Does
The **Project** module coordinates multi-stage commercial contracts and long-running service engagements tied to a Customer and Property.

### Key Features & Workflows Covered
- **Modal Linking Setup**: Selects the target Customer and Property inside the project creation modal before filling contract particulars.
- **Stage Progression Workflow**: Tracks projects sequentially through:
  - `Not Started` ➔ `In Progress` ➔ `On Hold` *(with hold remarks)* ➔ `Finished`
- **Updates, Search & History**: Edits project particulars, verifies project search in the listing table, and checks the audit trail.

---

## 12. Quotation Module

### What This Module Does
The **Quotation** module manages commercial price proposals sent to customers before billing.

### Key Features & Workflows Covered
- **Quote Creation & Editing**: Builds primary and secondary quotations with customer binding, line items, pricing, and terms.
- **Approval Status Lifecycle**:
  - Primary quote progression: `Draft` ➔ `Sent` ➔ `Accepted` (which unlocks **Generate Invoice**).
  - Secondary quote path: transitions to `Rejected`.
- **Filters & Relational Sub-Tabs**: Filters quotes by status, verifies appearance under the Customer's Quotations tab, inspects Line Items & linked Invoices sub-tabs, and audits history logs.

---

## 13. Invoice & Credit Note Module

### What This Module Does
The **Invoice & Credit Note** module handles commercial billing, Singapore 9% GST calculation, payment settlements, overpayments, and credit returns.

### Key Features & Workflows Covered
- **Two Creation Paths**:
  1. Generating an Invoice directly from an **Accepted Quotation**.
  2. Creating a **Direct Multi-Category Invoice** combining Products, Services, and Spare Parts.
- **Multi-Phase Settlement Flow**:
  - **Partial Payment**: Reduces balance due while keeping invoice unsettled.
  - **Full Payment**: Settles balance due to `$0.00` (`PAID`).
  - **Overpayment**: Handles payments exceeding invoice total and isolates surplus credit.
- **Credit Notes & Inventory Return**: Issues Credit Notes against invoices and verifies returned stock/balance reductions.
- **Mathematical Calculation Engine (67 Rules)**:
  - Verifies exact penny-accurate `Decimal` math across line discounts, document discounts, excluded Header/Note/Asset lines, Singapore **9% GST** (inclusive, exclusive, IRAS half-up/down rounding, zero-rated, exempt), and positive/negative adjustments.
  - Verifies the **\$30.00 `0%` Tax Adjustment ("ZR")** rule ensuring Info-Tech subtotals (`$3,030.00`) and Grand Totals (`$3,300.00`) match Happie FSM cleanly.
  - Blocks illegal arithmetic tampering (negative quantities, negative payments, discount overflow, or reverting a `PAID` invoice back to `DRAFT`).

---

## 14. Payment Module

### What This Module Does
The **Payment** module provides the dedicated accounts receivable transaction ledger showing all payments recorded against invoices.

### Key Features & Workflows Covered
- **Multi-Status Cross-Module Visibility**: Verifies that `PARTIALLY PAID`, `PAID`, and `OVERPAYMENT` transactions recorded on invoices appear accurately in the Payments section.
- **Payment Mode & Reference Tracking**: Audits Cash, Bank Transfer, Cheque, and PayNow modes, transaction IDs, and notes.
- **Barcode Search & 360 Detail Fidelity**: Searches payments by barcode, opens payment detail views, validates customer/address info, and verifies clickable hyperlinks back to the source Invoice.

---

## 15. Data Export Module

### What This Module Does
The **Data Export** module enables users to export full CRM and Sales datasets from Happie FSM to `.xlsx` Excel workbooks via the asynchronous **Export Hub**.

### Supported Export Streams (115 Total Audited Columns)
1. **Customer Export (18 Columns)**: Exports 6,200+ customer records and reconciles every column (`Status`, `Customer #`, `Display Name`, `Company Name`, `Email`, `Phone`, `Address`, `Postal`, totals, timestamps) against live API records.
2. **Quotation Export (37 Columns)**: Exports quotation lists with *"This Year"* date filtering and validates amounts, discounts, GST, statuses, and client fields.
3. **Invoice Export (45 Columns)**: Exports invoice ledgers and validates totals, paid/balance amounts, taxes, and payment terms.
4. **Payment Export (15 Columns)**: Exports payment reconciliation ledgers (`Payment #`, `Payment Date`, `Invoice #`, `Payment Mode`, `Amount Received`, transaction references, and notes).

---

## 16. Info-Tech Accounting Integration Module

### What This Module Does
The **Info-Tech Integration** module provides automated **one-way synchronization** from **Happie FSM ➔ Info-Tech Cloud Accounting**.

### Key Sync Sub-Modules
- **OAuth Gateway & Integration Settings**: Connects Happie FSM to Info-Tech organization tenant via OAuth consent & bearer tokens, and exposes real-time sync audit logs.
- **Customers ➔ Info-Tech Contacts**: Synchronizes Company & Individual customers (including UEN, phone formatting, billing/shipping addresses, and contact person arrays) and stores `infotech_id`.
- **Products, Services & Spare Parts ➔ Info-Tech Items**: Maps sellable items into Info-Tech inventory/non-inventory ledgers with IRAS GST tax codes (`SR`, `ZR`, `ES33`, `DS`) and GL revenue/expense accounts.
- **Invoices & Credit Notes Sync**: Pushes invoices across `Draft`, `Awaiting Payment`, `Paid`, and `Void` states while excluding non-billable Header/Asset/Note lines and preserving penny accuracy.
- **Receive Money & Overpayment / Credit Badges**: Syncs partial payments, marks surplus overpayments with the amber **`[Op]`** badge, marks credit note allocations with the amber **`[Cr]`** badge, and handles payment deletion balance restoration.
- **Defect Playbook Regressions**: Prevents regressions for 7 tracked production issues (`BUG-INFOTECH-001` through `007`, including item code length limits, badge colors, penny rounding, zero-tax lines, empty contact emails, and ghost balances).

---

## 17. Security & Audit Compliance Module

### What This Module Does
The **Security & Audit** module continuously tests Happie FSM and Info-Tech gateway APIs against OWASP security threats and financial integrity attacks.

### Key Protections Verified
- **Injection Defense**: Parameterized tests against SQL Injection (`DROP TABLE`, `UNION SELECT`, auth bypass) and Cross-Site Scripting (Polyglot XSS, `<script>`, `onerror` DOM events).
- **Authentication & Multi-Tenant Isolation**: Rejects invalid/expired bearer tokens, checks missing auth middleware, and prevents cross-organization data leaks (Tenant ID isolation).
- **IDOR / BOLA Prevention**: Confirms unauthorized users cannot read or tamper with another tenant's `ContactID` or `InvoiceTransID`.
- **Financial Abuse Guardrails**: Blocks negative payment siphoning, duplicate transaction reference double-spending, exchange rate tampering, and salami-slicing rounding exploits.
- **Data Privacy & Audit Immutability**: Verifies credentials and bank account numbers are never leaked in sync logs and that financial audit logs cannot be altered or deleted.
