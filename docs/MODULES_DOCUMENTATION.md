# Happie FSM Functional Handover Guide

## Purpose

This guide explains what the project tests the business modules to do. It is organized around the user and accounting workflows, rather than the code folders. Each module section includes its purpose, the steps and outcomes covered by the tests, and a flow diagram.

The descriptions below reflect the behavior exercised by the current automated scenarios. They are a practical handover view, not a substitute for approved product requirements or accounting policy. When a test and a current business rule disagree, confirm the expected rule with the product owner before changing either.

## How the workflows fit together

Happie uses customer and catalog information to build quotations and invoices. Operational records connect staff, sites, assets, projects, leave, and suppliers to service delivery. Payments and credit notes affect invoice balances. Exports validate that records can be extracted for reporting. The Info-Tech integration checks that selected Happie records are represented in a separate accounting system and that status, money, and audit information stay consistent.

![Overall functional flow](functional_flows/overall.svg)

## A. Customer and operational records

### 1. Customers

**Purpose:** Maintain company and individual customer profiles used by quotations, invoices, sites, and customer-installed equipment.

**Functionality covered:** The tested flow creates both a company and an individual, reads their details back, edits profile information, checks required-field rejection, searches and filters the customer list, and deactivates/reactivates records. Company details include Singapore business identifiers and addresses; individual details include person and contact information. Related quotations and invoices should appear against the right customer. Address changes are checked for the expected billing/property relationship, and the history view is checked for changes.

![Customer module flow](functional_flows/customer.svg)

### 2. Sites and properties

**Purpose:** Represent customer branches, facilities, and service locations. A customer can have a primary location and additional sites.

**Functionality covered:** Create and update a primary site, then create and update a secondary site; search and filter the site list; confirm each site is linked to its customer; inspect the site's visits area; and verify its change history. Site records hold location details used when work is assigned or performed.

![Site module flow](functional_flows/site.svg)

### 3. Customer-installed assets

**Purpose:** Track equipment belonging to a customer and installed at a customer location. This is the installed base used to understand what equipment may need service.

**Functionality covered:** Validate required fields, create an asset with customer/site and equipment identifiers, find it in the list, inspect details and sub-tabs, confirm it appears from the customer record, edit it, deactivate/reactivate it, and inspect history. The relationship to the customer is a key part of the workflow.

![Customer asset module flow](functional_flows/customer_asset.svg)

### 4. Company assets

**Purpose:** Maintain the service company's own equipment, tools, or fleet. These are internal resources and are separate from customer-owned installed assets.

**Functionality covered:** Check the asset list and required-field validation, create a company asset with its identifying details, search for it, inspect detail tabs, edit its profile, deactivate/reactivate it, and verify status/history. The tests focus on record lifecycle and traceability; they do not represent a full maintenance-planning specification.

![Company asset module flow](functional_flows/company_asset.svg)

### 5. Technicians

**Purpose:** Maintain field personnel information so the organization can identify and assign service staff.

**Functionality covered:** Check the technician list, reject incomplete required data, create and find a technician, inspect the full detail view and tabs, update the profile, deactivate/reactivate the technician, and verify the recorded history. The tested lifecycle emphasizes accurate identity/profile details and whether the person is active.

![Technician module flow](functional_flows/technician.svg)

### 6. Technician leave

**Purpose:** Record time away from work and control whether a leave request has been approved.

**Functionality covered:** Confirm invalid or incomplete requests cannot be saved, submit a leave application, search and filter requests, review its detail and analytics/quota information, approve the request, and confirm the status/history. The test suite checks the request-to-approval path and the displayed leave balance context.

![Leave module flow](functional_flows/leave.svg)

### 7. Projects

**Purpose:** Track commercial or customer work as a project with customer/property context and a progress stage.

**Functionality covered:** Set up or select the customer and property, create a project, review and edit its particulars, then move it through the tested stages: **Not Started → In Progress → On Hold → Finished**. The hold step includes remarks. Search and history checks confirm the project can be found and its state changes are traceable.

![Project module flow](functional_flows/project.svg)

## B. Sellable catalog and purchasing

### 8. Products

**Purpose:** Maintain physical goods that can be quoted or invoiced, with sale pricing and inventory-related information.

**Functionality covered:** Validate required product fields, create a product, search for the exact record, inspect its detail tabs, verify pricing/inventory information, update its profile, deactivate/reactivate it, and verify history. Product records are also part of the accounting item synchronization and invoice calculation scenarios.

![Product module flow](functional_flows/product.svg)

### 9. Services

**Purpose:** Maintain billable service offerings, such as labor or other non-stock work, including the service rate and tax behavior.

**Functionality covered:** Reject incomplete service data, create a service, find and inspect it, verify details/sub-tabs, update the profile, deactivate/reactivate it, and confirm history. Service items may be used as invoice lines and are included in the accounting item mapping checks.

![Service module flow](functional_flows/service.svg)

### 10. Spare parts

**Purpose:** Maintain replacement components with purchase cost and selling price information for service and sales workflows.

**Functionality covered:** Validate required data, create and locate a part, inspect its details, edit pricing/profile information, deactivate/reactivate it, and verify history. Parts are catalog records; tests separately verify their downstream accounting-item representation.

![Spare part module flow](functional_flows/part.svg)

### 11. Suppliers

**Purpose:** Maintain vendor records and connect suppliers with the products or parts they provide.

**Functionality covered:** Create and read a primary supplier, edit its details, create a second supplier, check required-field validation and list search/filter behavior, deactivate/reactivate a supplier, confirm related products and address behavior, and inspect audit history. Singapore address and tax/business details are included in the tested data validation.

![Supplier module flow](functional_flows/supplier.svg)

## C. Sales, billing, and money

### 12. Quotations

**Purpose:** Prepare a proposed sale for a customer, communicate it, record the customer's decision, and provide the accepted quotation as an invoice starting point.

**Functionality covered:** Create and edit a quotation, verify customer and line items, send it, accept it, and separately test a rejected quotation. Search/status filters, customer-to-quotation visibility, line-item/invoice detail tabs, and change history are checked. In the tested workflow, acceptance unlocks the invoice action.

![Quotation module flow](functional_flows/quotation.svg)

### 13. Invoices and credit notes

**Purpose:** Bill a customer for products and services, calculate taxes and balances, record settlement, and correct billed value through a credit note when needed.

**Functionality covered:** The suite creates a customer and quotation, accepts the quotation, converts it into an invoice, checks invoice/payment details, records partial and full payments, and exercises overpayment. It also creates a credit note and checks inventory return behavior. A separate direct-invoice case covers multiple item categories. Customer/quotation relationships and invoice history are verified.

**Tested balance relationship:** In general, the outstanding amount is reduced by valid payments and credits. If receipts exceed the amount due, the excess is treated as overpayment/surplus in the tested scenarios. Status restrictions are checked separately in the calculation matrix.

![Invoice module flow](functional_flows/invoice.svg)

### 14. Ad Hoc service visit

**Purpose:** Create a one-time service visit for a specific customer request. It is used when work is requested as an individual event rather than generated from a repeating service schedule.

**Typical functional flow:** Select the customer and service location, choose the service/work request, enter the visit details, assign the technician and visit time, then create the visit. Open the created visit to display its Service Form, which is the working form for recording the service performed.

**Important distinction:** An Ad Hoc visit is a single service event. Creating it does not establish future visits on a recurring schedule.

**Coverage note:** There is no dedicated Ad Hoc visit test suite in the current checkout. This section records the requested user workflow; exact visit fields and Service Form contents should follow the active product configuration.

![Ad Hoc service visit flow](functional_flows/adhoc.svg)

### 15. Recurring service visits

**Purpose:** Plan repeated service visits for an ongoing customer service arrangement, such as scheduled maintenance. The recurrence represents when service is due; each due occurrence becomes a visit that can be assigned and worked separately.

**Typical functional flow:** Select the customer and service location, choose the recurring service, set the recurrence schedule, and identify the technician or resource if required. When a service occurrence is due, create or confirm that visit. Open the visit to display its Service Form so the technician can record the work for that occurrence.

**Important distinction:** The recurring schedule controls future service occurrences. Each occurrence should have its own visit and Service Form, keeping the work record for one cycle separate from other visits. Updating or stopping the schedule concerns future visits; it should not remove the record of completed work.

**Coverage note:** The current checkout has no dedicated recurring-visit test module. Exact recurrence options, automatic visit generation, assignment rules and schedule controls should follow the active product configuration.

![Recurring service visit flow](functional_flows/recurring.svg)

### 16. Payments: ledger verification

**Purpose:** Provide a payment-side view of receipts and preserve their link back to the invoice they settle.

**Functionality covered:** Check ledger columns and records, search a payment by its reference/barcode, inspect amount/mode/reference/notes, open payment details, follow the related invoice link, and compare multi-phase payment entries. This suite emphasizes record visibility and relationship fidelity.

![Payment ledger flow](functional_flows/payment_ledger.svg)

### 17. Payment and invoice status behavior

**Purpose:** Explain how invoice status reflects the outstanding balance and how each receipt appears in the separate payment ledger. An invoice status describes the invoice's settlement condition; a payment record describes an individual receipt. One invoice can therefore have several payment records.

| Invoice state | What it means to the user | Balance / payment behavior checked |
| --- | --- | --- |
| **Unpaid / Awaiting Payment** | The invoice has been issued or is due for collection, but no receipt has reduced its balance. | The amount due remains outstanding; the invoice is not counted as settled. |
| **Partially Paid** | At least one valid receipt has been recorded, but the invoice is not fully settled. | Each receipt remains visible in the payment ledger; the due balance is reduced by the received amount and remains positive. |
| **Paid** | Receipts have settled the amount due. | The remaining balance reaches zero. The tests check the final receipt and payment detail against the invoice. |
| **Overpayment** | The recorded receipt is greater than the amount due. | The invoice is settled and the excess is shown as a surplus/overpayment condition, not hidden as an ordinary exact settlement. The security/calculation checks also verify surplus isolation. |
| **Credit Note Applied** | A credit reduces the amount collectible without being a cash receipt. | The credit is associated with the invoice and reduces its outstanding amount; payment and credit effects must not be confused. |
| **Bad Debt** | An outstanding amount is written off in the tested calculation model. | The balance is cleared by write-off, not by inventing a payment receipt. |
| **Cancelled / Void** | The invoice is withdrawn from collection. | Cancellation is treated as a distinct invoice outcome; the calculation checks disallow cancelling an already paid invoice. |

**How the status is interpreted:** first compare the invoice amount with valid receipts and credits. A positive remaining amount after a receipt means **Partially Paid**; a zero balance means **Paid**; a receipt above the amount due means **Overpayment** with a separately identifiable surplus. A credit note or write-off changes the amount due through its own transaction type. These are not interchangeable payment methods.

**Functionality covered:** Inspect partial, full, and overpayment records in the payment list and detail views, then reconcile the payment entries against the corresponding invoice state. The separate invoice calculation matrix checks credit-note reductions, bad-debt write-off, cancellation constraints and status reversion protections.

![Payment status flow](functional_flows/payment_status.svg)

## D. Export and accounting checks

### 18. Customer export

**Purpose:** Verify that customer information can be exported and that the downloaded data contains the expected customer records and fields.

**Functionality covered:** Request the export, wait for its completion, download the workbook, read the rows and columns, and validate field/schema and data consistency. This checks the reporting path independently from the interactive customer detail screens.

![Customer export flow](functional_flows/customer_export.svg)

### 19. Quotation export

**Purpose:** Verify the quotation spreadsheet, including its customer, dates/status, line details and commercial totals.

**Functionality covered:** Select/request the export, apply the tested filters, download the workbook, then check its schema and values. Expected rows and amounts are sensitive to the selected date/status filters, so a mismatch should be investigated against the actual export before changing expectations.

![Quotation export flow](functional_flows/quotation_export.svg)

### 20. Invoice export

**Purpose:** Verify the invoice spreadsheet used for billing and reconciliation.

**Functionality covered:** Request and download invoice data, inspect the expected invoice fields, and compare customer, line/amount, tax, total and balance information. The export checks complement the UI invoice lifecycle and calculation matrix.

![Invoice export flow](functional_flows/invoice_export.svg)

### 21. Payment export

**Purpose:** Verify that payment transactions can be extracted for reconciliation.

**Functionality covered:** Download payment rows and check transaction references, modes, dates, amounts and invoice linkage fields. A valid export should retain the relationship and values needed to reconcile receipts against invoices.

![Payment export flow](functional_flows/payment_export.svg)

### 22. Info-Tech integration overview

**Purpose:** Check the one-way accounting gateway from Happie FSM into Info-Tech Accounting, including connection state, sync actions, logs, status badges, and error/retry visibility.

**Functionality covered:** Inspect the integration settings and gateway status, begin connection authorization, trigger manual or bulk sync, inspect logs and filters, and verify that failure reasons and retry states are visible. The integration tests also check that repeated sync actions do not create duplicate remote records where idempotency is expected.

![Info-Tech integration flow](functional_flows/infotech_overview.svg)

### 23. Customer and contact synchronization

**Purpose:** Create or update the accounting contact corresponding to a Happie customer and retain the remote identifier for later synchronization.

**Functionality covered:** Company and individual customer records are synced, then checked for contact name/code, email/phone, company registration number, website and billing/shipping address mapping. Contact persons cascade to the remote contact. Deactivation/reactivation and repeat-sync behavior are checked. Missing mandatory customer fields should prevent an invalid sync, and sync logs provide an audit trail.

![Info-Tech customer sync flow](functional_flows/infotech_customer.svg)

### 24. Product, service and part item synchronization

**Purpose:** Represent eligible Happie catalog entries as accounting items with usable item codes, names, prices, tax and status.

**Functionality covered:** Sync products, services and spare parts, validate field parity, map type and unit, check sales/purchase price and active-state behavior, and confirm mandatory-field gates. Duplicate item codes, missing required fields, negative prices, and invalid tax mapping are specifically treated as errors to resolve. Some general or non-sellable line types are intentionally excluded from accounting item sync.

![Info-Tech item sync flow](functional_flows/infotech_items.svg)

### 25. Invoice synchronization and status mapping

**Purpose:** Push an eligible Happie invoice to Info-Tech with its customer, line items, amounts, tax and current status.

**Functionality covered:** Confirm the customer is already synced, include eligible catalog items, calculate the invoice payload, create or update the remote invoice, and retain the remote transaction reference. Draft/sent/awaiting-payment/paid/void and credit-note states are checked against the status taxonomy used by the integration. Failure responses, logs, resync behavior and excluded lines are part of the workflow.

![Info-Tech invoice sync flow](functional_flows/infotech_invoice.svg)

### 26. Payment synchronization

**Purpose:** Synchronize a receipt against an existing remote invoice and keep the remote remaining balance consistent with Happie's payment state.

**Functionality covered:** Map payment method, amount, reference/transaction ID, notes and timestamp; apply partial or full receipts; handle overpayment according to the tested receive type; and verify idempotent resync. Payment sync depends on the invoice/customer being available remotely. The tests include a regression for a fully settled invoice being sent with the wrong accounting status.

![Info-Tech payment sync flow](functional_flows/infotech_payment.svg)

### 27. Integration failure and retry workflow

**Purpose:** Make sync failures actionable and keep a failed attempt distinguishable from a successful one.

**Functionality covered:** A sync attempt is logged with its module, record, payload/result and status. The UI should expose a useful error state/tooltip. The user can correct the data or connection issue and retry manually or through bulk sync. A repeated successful sync should retain a single logical remote record when the operation is idempotent. Defect tests cover false-positive success, conflated logs, duplicate item code handling, OAuth consent validation, invoice API errors and settled-status rejection.

![Integration retry flow](functional_flows/infotech_retry.svg)

## E. Financial rules and security behavior

### 28. Invoice calculation matrix

**Purpose:** Independently verify invoice arithmetic and state changes with deterministic financial inputs.

**Functionality covered:** The matrix tests quantity × unit price, line and document discounts, GST-inclusive and exclusive calculation, Singapore GST rounding, zero-rated/exempt values, positive/negative adjustments, and the effect of payments and credit notes on balance. It also checks invalid negative quantities/values, excessive discounts, precision drift, status reversion and high-value boundaries. Money behavior is checked to cents using decimal arithmetic.

The `Adjustment` line at $30 with zero-rated tax is a specific reconciliation scenario represented in the suite. It is not presented here as a general invoice policy.

![Invoice calculation flow](functional_flows/invoice_calculation.svg)

### 29. Security and financial abuse checks

**Purpose:** Check that integration endpoints reject unauthorized, malformed, cross-tenant or financially inconsistent operations and do not expose sensitive audit data.

**Functionality covered:** Validate request contracts for customer, item, invoice, receipt and credit-note operations; reject missing/invalid authentication; enforce organization scoping; sanitize injection-like input; prevent duplicate payment abuse and negative-value siphoning; check precision/currency boundaries; and ensure sync logs do not reveal credentials or bank details. The suite also checks audit-log immutability and record-level access boundaries.

![Security check flow](functional_flows/security.svg)

## What a successful end-to-end business journey looks like

1. Create or select the customer and its site/contact details.
2. Make the relevant products, services or parts available in the catalog.
3. For one-time work, create an Ad Hoc visit; for ongoing service, create or maintain a recurring visit schedule. Open the resulting visit and use its Service Form.
4. For quoted work, prepare a quotation and send it to the customer; acceptance unlocks invoice creation in the tested workflow.
5. Create each invoice, confirm its line values, tax and total, and sync it if accounting integration applies.
6. Record receipts. Partial receipts reduce the balance; full settlement reaches zero; overpayment is separately identified.
7. If correcting a billed amount, use the credit-note path and verify the adjusted balance and any inventory return behavior.
8. Export records or inspect reports to reconcile UI, spreadsheet and accounting representations.
9. Use sync logs and audit history to understand changes or resolve a failure.

## Business terms used in this guide

| Term | Meaning in the tested workflows |
| --- | --- |
| Active / inactive | A record can be hidden from ordinary operational selection without erasing its history; the tests exercise deactivation and reactivation. |
| Soft deactivation | Change the record's availability state while preserving the record and its relationships/history. |
| Idempotent sync | Repeating the same sync should update/confirm the same remote record instead of creating unintended duplicates. |
| Partial payment | A receipt that reduces, but does not clear, the invoice balance. |
| Overpayment | Receipt value exceeds the amount due; the excess should be represented distinctly. |
| Credit note | A correction/credit associated with an invoice that reduces the amount collectible. |
| Sync log | A record of integration attempts and their outcomes, used to diagnose and audit sync behavior. |

## Handover notes

- Treat each diagram as the tested functional path, not a guarantee that every optional path in the live product is covered.
- Confirm the environment before running flows that create customers, invoices, payments or remote accounting records.
- Review the resulting record and sync log before retrying a failed integration scenario; retries can alter remote state.
- Use the matching HTML report and screenshot as evidence for the exact run; old reports may describe earlier application behavior.
- For a new requirement, identify which business outcome changes, update its scenario and diagram, and confirm downstream effects on invoice balances, exports and Info-Tech sync.
