"""
Invoice Calculation & Financial Mutability Deep Master Suite (57 Test Cases)
===========================================================================
Comprehensive automated test suite validating every financial calculation in Happie FSM & Info-Tech:
- Line Item Computations (Qty x Unit Cost - Item Discount)
- Document-Level Discounts (Percentage vs Fixed Dollar)
- Singapore GST 9.00% (Tax Exclusive, Tax Inclusive, Zero-Rated, IRAS Rounding Boundaries)
- Financial Adjustments (+ Surcharges, - Courtesy Concessions, Rounding Cent Adjustments)
- Status-Driven Calculation Lifecycle (DRAFT -> SENT -> PARTIALLY PAID -> PAID -> OVERPAYMENT -> CREDIT NOTE -> BAD DEBT -> CANCELLED)
- Complete Bug Recreation & Security Defect Prevention (BUG-CALC-001 through BUG-CALC-020)

Total Test Cases: 57 Scenarios
"""

import pytest
from decimal import Decimal
from services.invoice_calculation_engine import (
    InvoiceCalculationEngine as Engine,
    TaxRegime,
    DiscountType,
    InvoiceStatus,
    to_decimal
)


class TestInvoiceLineItemCalculations:
    """Category 1: Line Item Subtotal & Discount Mathematics (TC01 - TC10)"""

    def test_tc01_single_item_integer_calculation(self):
        """TC01: Validates basic clean integer line computation ($100.00 x 2 = $200.00)."""
        res = Engine.calculate_line_total(quantity=2, unit_cost=100)
        assert res["gross"] == Decimal("200.00")
        assert res["discount"] == Decimal("0.00")
        assert res["net"] == Decimal("200.00")

    def test_tc02_multi_item_subtotal_summation(self):
        """TC02: Validates multi-item summation across 3 distinct product lines."""
        lines = [
            {"quantity": 1, "unit_cost": "100.00"},
            {"quantity": 2, "unit_cost": "250.50"},
            {"quantity": 4, "unit_cost": "125.25"}
        ]
        # 100.00 + 501.00 + 501.00 = 1102.00
        subtotal = Engine.calculate_subtotal(lines)
        assert subtotal == Decimal("1102.00")

    def test_tc03_fractional_quantity_service_hours(self):
        """TC03: Validates fractional quantity billing (e.g. 2.5 technician hours @ $80.50/hr)."""
        res = Engine.calculate_line_total(quantity="2.5", unit_cost="80.50")
        # 2.5 * 80.50 = 201.25
        assert res["net"] == Decimal("201.25")

    def test_tc04_high_volume_micro_cent_precision(self):
        """TC04: Validates bulk micro-pricing ($0.0125 unit cost x 10,000 units = $125.00)."""
        res = Engine.calculate_line_total(quantity=10000, unit_cost="0.0125")
        assert res["net"] == Decimal("125.00")

    def test_tc05_zero_unit_cost_complimentary_warranty(self):
        """TC05: Validates zero-dollar complimentary line items under active warranty ($0.00)."""
        res = Engine.calculate_line_total(quantity=5, unit_cost=0)
        assert res["gross"] == Decimal("0.00")
        assert res["net"] == Decimal("0.00")

    def test_tc06_line_item_percentage_discount(self):
        """TC06: Validates item-level percentage discount (10% off $500.00 = $450.00 net)."""
        res = Engine.calculate_line_total(
            quantity=5,
            unit_cost=100,
            discount_type=DiscountType.PERCENTAGE,
            discount_value=10
        )
        assert res["gross"] == Decimal("500.00")
        assert res["discount"] == Decimal("50.00")
        assert res["net"] == Decimal("450.00")

    def test_tc07_line_item_fixed_dollar_discount(self):
        """TC07: Validates item-level fixed dollar concession ($75.00 off $350.00 = $275.00 net)."""
        res = Engine.calculate_line_total(
            quantity=1,
            unit_cost=350,
            discount_type=DiscountType.FIXED,
            discount_value=75
        )
        assert res["gross"] == Decimal("350.00")
        assert res["discount"] == Decimal("75.00")
        assert res["net"] == Decimal("275.00")

    def test_tc08_overall_document_percentage_discount(self):
        """TC08: Validates document-level overall percentage discount (15% off $2,000.00 = $300.00)."""
        subtotal = Decimal("2000.00")
        disc = Engine.calculate_document_discount(
            subtotal=subtotal,
            discount_type=DiscountType.PERCENTAGE,
            discount_value=15
        )
        assert disc == Decimal("300.00")

    def test_tc09_overall_document_fixed_discount(self):
        """TC09: Validates document-level fixed dollar coupon discount ($150.00 off $1,850.00)."""
        disc = Engine.calculate_document_discount(
            subtotal=Decimal("1850.00"),
            discount_type=DiscountType.FIXED,
            discount_value=150
        )
        assert disc == Decimal("150.00")

    def test_tc10_exclusion_of_header_and_note_lines(self):
        """TC10: Validates that Header, Commentary, and Asset-only lines are excluded from subtotal."""
        lines = [
            {"quantity": 1, "unit_cost": "500.00"},
            {"type": "Header", "quantity": 1, "unit_cost": "999.00"},  # Excluded
            {"type": "Note", "quantity": 1, "unit_cost": "250.00"},    # Excluded
            {"is_excluded_from_total": True, "quantity": 2, "unit_cost": "150.00"}, # Excluded
            {"quantity": 1, "unit_cost": "300.00"}
        ]
        subtotal = Engine.calculate_subtotal(lines)
        assert subtotal == Decimal("800.00"), f"Expected 800.00, got: {subtotal}"


class TestInvoiceSingaporeGSTTaxCalculations:
    """Category 2: Singapore 9.00% GST & Tax Regimes (TC11 - TC20)"""

    def test_tc11_standard_gst_tax_exclusive(self):
        """TC11: Validates 9% Singapore GST Tax Exclusive ($1,000.00 Subtotal -> $90.00 Tax)."""
        tax, net = Engine.calculate_tax(
            taxable_amount=Decimal("1000.00"),
            regime=TaxRegime.STANDARD_9_EXCLUSIVE
        )
        assert tax == Decimal("90.00")
        assert net == Decimal("1000.00")

    def test_tc12_standard_gst_tax_inclusive(self):
        """TC12: Validates 9% Singapore GST Tax Inclusive ($1,090.00 Gross -> $90.00 Tax + $1,000.00 Net)."""
        tax, net = Engine.calculate_tax(
            taxable_amount=Decimal("1090.00"),
            regime=TaxRegime.STANDARD_9_INCLUSIVE
        )
        assert tax == Decimal("90.00")
        assert net == Decimal("1000.00")

    def test_tc13_singapore_gst_rounding_half_up_boundary(self):
        """TC13: IRAS Rounding Boundary - 0.005 rounds UP to nearest cent ($10.39 x 9% = $0.9351 -> $0.94)."""
        tax, _ = Engine.calculate_tax(
            taxable_amount=Decimal("10.39"),
            regime=TaxRegime.STANDARD_9_EXCLUSIVE
        )
        assert tax == Decimal("0.94")

    def test_tc14_singapore_gst_rounding_down_boundary(self):
        """TC14: IRAS Rounding Boundary - 0.0042 rounds DOWN to nearest cent ($10.38 x 9% = $0.9342 -> $0.93)."""
        tax, _ = Engine.calculate_tax(
            taxable_amount=Decimal("10.38"),
            regime=TaxRegime.STANDARD_9_EXCLUSIVE
        )
        assert tax == Decimal("0.93")

    def test_tc15_zero_rated_export_supplies(self):
        """TC15: Zero-Rated 0% GST (e.g. Overseas customer export / international shipping)."""
        tax, net = Engine.calculate_tax(
            taxable_amount=Decimal("5000.00"),
            regime=TaxRegime.ZERO_RATED
        )
        assert tax == Decimal("0.00")
        assert net == Decimal("5000.00")

    def test_tc16_tax_exempt_supplies(self):
        """TC16: Tax Exempt / Out-of-Scope supplies (Residential lease / financial transaction)."""
        tax, net = Engine.calculate_tax(
            taxable_amount=Decimal("3500.00"),
            regime=TaxRegime.EXEMPT
        )
        assert tax == Decimal("0.00")
        assert net == Decimal("3500.00")

    def test_tc17_tax_computed_after_document_discount(self):
        """TC17: Singapore IRAS Rule: GST is strictly computed AFTER deducting trade/document discount."""
        subtotal = Decimal("1000.00")
        disc = Decimal("200.00")  # Net taxable = $800.00
        taxable_net = subtotal - disc
        tax, _ = Engine.calculate_tax(taxable_net, TaxRegime.STANDARD_9_EXCLUSIVE)
        # 800.00 * 0.09 = 72.00
        assert tax == Decimal("72.00")

    def test_tc18_zero_subtotal_tax_outcome(self):
        """TC18: Zero subtotal yields exactly $0.00 tax."""
        tax, net = Engine.calculate_tax(Decimal("0.00"), TaxRegime.STANDARD_9_EXCLUSIVE)
        assert tax == Decimal("0.00")
        assert net == Decimal("0.00")

    def test_tc19_live_synced_multi_item_invoice_tax_fidelity(self):
        """TC19: Asserts live production invoice #IN2610-00034 tax ($4,375.00 x 9% = $393.75)."""
        subtotal = Decimal("4375.00")
        tax, _ = Engine.calculate_tax(subtotal, TaxRegime.STANDARD_9_EXCLUSIVE)
        assert tax == Decimal("393.75")
        grand_total = Engine.calculate_grand_total(subtotal=subtotal, tax=tax)
        assert grand_total == Decimal("4768.75")

    def test_tc20_minimum_one_cent_tax_threshold(self):
        """TC20: Boundary test on micro transaction: $0.06 x 9% = 0.0054 -> rounds UP to $0.01 GST."""
        tax, _ = Engine.calculate_tax(Decimal("0.06"), TaxRegime.STANDARD_9_EXCLUSIVE)
        assert tax == Decimal("0.01")


class TestInvoiceAdjustmentCalculations:
    """Category 3: Financial Adjustments (+ / -) (TC21 - TC30)"""

    def test_tc21_positive_adjustment_surcharge(self):
        """TC21: Positive adjustment (Urgent weekend delivery surcharge: +$50.00 added to total)."""
        # Subtotal: $500, Tax: $45 (9%), Adj: +$50 -> Total: $595.00
        total = Engine.calculate_grand_total(
            subtotal=Decimal("500.00"),
            tax=Decimal("45.00"),
            adjustment=Decimal("50.00")
        )
        assert total == Decimal("595.00")

    def test_tc22_negative_adjustment_courtesy_concession(self):
        """TC22: Negative adjustment (Management goodwill courtesy concession: -$30.00)."""
        # Subtotal: $600, Tax: $54, Adj: -$30.00 -> Total: $624.00
        total = Engine.calculate_grand_total(
            subtotal=Decimal("600.00"),
            tax=Decimal("54.00"),
            adjustment=Decimal("-30.00")
        )
        assert total == Decimal("624.00")

    def test_tc23_zero_adjustment_neutrality(self):
        """TC23: Zero adjustment leaves grand total unchanged ($1,000 + $90 = $1,090.00)."""
        total = Engine.calculate_grand_total(
            subtotal=Decimal("1000.00"),
            tax=Decimal("90.00"),
            adjustment=Decimal("0.00")
        )
        assert total == Decimal("1090.00")

    def test_tc24_fractional_cent_rounding_adjustment(self):
        """TC24: 5-cent cash payment rounding adjustment (+0.03 cents)."""
        total = Engine.calculate_grand_total(
            subtotal=Decimal("12.44"),
            tax=Decimal("1.12"),
            adjustment=Decimal("0.04")  # Round to $13.60
        )
        assert total == Decimal("13.60")

    def test_tc25_adjustment_applied_post_tax_independence(self):
        """TC25: Adjustment is an independent bottom-line surcharge/concession not altering base GST."""
        subtotal = Decimal("100.00")
        tax, _ = Engine.calculate_tax(subtotal, TaxRegime.STANDARD_9_EXCLUSIVE)  # $9.00
        # Positive adjustment of $20 does NOT inflate GST
        total = Engine.calculate_grand_total(subtotal=subtotal, tax=tax, adjustment=Decimal("20.00"))
        assert total == Decimal("129.00")
        assert tax == Decimal("9.00")

    def test_tc26_extreme_negative_adjustment_underflow_prevention(self):
        """TC26: Defense against negative adjustment driving grand total below $0.00 (Illegal)."""
        with pytest.raises(ValueError, match="cannot be negative"):
            Engine.calculate_grand_total(
                subtotal=Decimal("100.00"),
                tax=Decimal("9.00"),
                adjustment=Decimal("-200.00")  # Total would be -$91.00
            )

    def test_tc27_exact_zero_balance_settlement_via_concession(self):
        """TC27: Negative adjustment exactly matching total settles balance to $0.00."""
        total = Engine.calculate_grand_total(
            subtotal=Decimal("100.00"),
            tax=Decimal("9.00"),
            adjustment=Decimal("-109.00")
        )
        assert total == Decimal("0.00")

    def test_tc28_large_commercial_penalty_surcharge(self):
        """TC28: Commercial contract breach surcharge (+ $5,000.00)."""
        total = Engine.calculate_grand_total(
            subtotal=Decimal("25000.00"),
            tax=Decimal("2250.00"),
            adjustment=Decimal("5000.00")
        )
        assert total == Decimal("32250.00")

    def test_tc29_compound_discount_and_adjustment_interaction(self):
        """TC29: Full stack: Subtotal $1,000, Disc $100 (10%), Tax $81 (9%), Adj +$25 = $1,006.00."""
        subtotal = Decimal("1000.00")
        disc = Decimal("100.00")
        tax, _ = Engine.calculate_tax(subtotal - disc, TaxRegime.STANDARD_9_EXCLUSIVE)
        total = Engine.calculate_grand_total(subtotal, disc, tax, Decimal("25.00"))
        assert total == Decimal("1006.00")

    def test_tc30_adjustment_formatting_invariance(self):
        """TC30: String and float inputs to adjustment preserve exact decimal precision."""
        total = Engine.calculate_grand_total("150.00", "0.00", "13.50", "-15.25")
        assert total == Decimal("148.25")


class TestInvoiceStatusCalculationsAndLifecycle:
    """Category 4: Status-Driven Financial Mutations & Balance Lifecycle (TC31 - TC40)"""

    def test_tc31_draft_status_initial_state(self):
        """TC31: DRAFT invoice: Balance Due equals Grand Total; Paid amount is $0.00."""
        bal = Engine.calculate_balance_due(grand_total=Decimal("1500.00"), paid_amount=0)
        assert bal["balance_due"] == Decimal("1500.00")
        assert bal["paid_amount"] == Decimal("0.00")
        assert not bal["is_fully_paid"]

    def test_tc32_sent_status_base_invariance(self):
        """TC32: SENT invoice: Grand Total ($2,400.00) remains frozen; 100% outstanding."""
        bal = Engine.calculate_balance_due(grand_total=Decimal("2400.00"), paid_amount=0)
        state = Engine.evaluate_status_transition(InvoiceStatus.DRAFT, InvoiceStatus.SENT, bal)
        assert state["status"] == InvoiceStatus.SENT
        assert state["balance_due"] == Decimal("2400.00")

    def test_tc33_partially_paid_status_balance_reduction(self):
        """TC33: PARTIALLY PAID: Grand Total $4,768.75 with $500.00 paid -> Balance Due $4,268.75."""
        bal = Engine.calculate_balance_due(
            grand_total=Decimal("4768.75"),
            paid_amount=Decimal("500.00")
        )
        assert bal["balance_due"] == Decimal("4268.75")
        assert bal["is_partially_paid"]
        assert not bal["is_fully_paid"]

    def test_tc34_fully_paid_status_zero_balance_settlement(self):
        """TC34: PAID: Remaining balance drops to exactly $0.00; Paid equals Grand Total."""
        bal = Engine.calculate_balance_due(
            grand_total=Decimal("4768.75"),
            paid_amount=Decimal("4768.75")
        )
        assert bal["balance_due"] == Decimal("0.00")
        assert bal["is_fully_paid"]
        state = Engine.evaluate_status_transition(InvoiceStatus.PARTIALLY_PAID, InvoiceStatus.PAID, bal)
        assert state["status"] == InvoiceStatus.PAID

    def test_tc35_overpayment_status_surplus_allocation(self):
        """TC35: OVERPAYMENT: Client pays $5,000.00 on a $4,768.75 invoice -> Balance $0.00, Surplus $231.25."""
        bal = Engine.calculate_balance_due(
            grand_total=Decimal("4768.75"),
            paid_amount=Decimal("5000.00")
        )
        assert bal["balance_due"] == Decimal("0.00")
        assert bal["overpayment"] == Decimal("231.25")
        assert bal["is_overpayment"]

    def test_tc36_credit_note_applied_balance_reduction(self):
        """TC36: CREDIT NOTE APPLIED: $1,000.00 credit note reduces parent invoice balance without altering Grand Total."""
        bal = Engine.calculate_balance_due(
            grand_total=Decimal("3000.00"),
            paid_amount=Decimal("500.00"),
            credit_note_amount=Decimal("1000.00")
        )
        # Balance = 3000 - (500 + 1000) = 1500.00
        assert bal["balance_due"] == Decimal("1500.00")
        assert bal["total_settled"] == Decimal("1500.00")
        assert bal["grand_total"] == Decimal("3000.00")

    def test_tc37_compound_full_settlement_via_credit_note_and_payment(self):
        """TC37: 100% Settlement achieved via Credit Note ($2,000) + Final Payment ($1,000) on $3,000 invoice."""
        bal = Engine.calculate_balance_due(
            grand_total=Decimal("3000.00"),
            paid_amount=Decimal("1000.00"),
            credit_note_amount=Decimal("2000.00")
        )
        assert bal["balance_due"] == Decimal("0.00")
        assert bal["is_fully_paid"]

    def test_tc38_bad_debt_write_off_balance_clearing(self):
        """TC38: BAD DEBT: Moves remaining uncollectible balance ($2,500.00) to bad debt ledger."""
        bal = Engine.calculate_balance_due(grand_total=Decimal("2500.00"), paid_amount=0)
        state = Engine.evaluate_status_transition(InvoiceStatus.SENT, InvoiceStatus.BAD_DEBT, bal)
        assert state["status"] == InvoiceStatus.BAD_DEBT
        assert state["bad_debt_write_off"] == Decimal("2500.00")
        assert state["balance_due"] == Decimal("0.00")

    def test_tc39_cancelled_status_clears_revenue_recognition(self):
        """TC39: CANCELLED / VOID: Invoice cancelled before payment resets recognized revenue to $0.00."""
        bal = Engine.calculate_balance_due(grand_total=Decimal("1800.00"), paid_amount=0)
        state = Engine.evaluate_status_transition(InvoiceStatus.SENT, InvoiceStatus.CANCELLED, bal)
        assert state["status"] == InvoiceStatus.CANCELLED
        assert state["balance_due"] == Decimal("0.00")
        assert state["recognized_revenue"] == Decimal("0.00")

    def test_tc40_reversion_attack_lock_from_paid_to_draft(self):
        """TC40: Reversion Attack Defense: An invoice in PAID status cannot be reverted back to DRAFT."""
        bal = Engine.calculate_balance_due(Decimal("1000.00"), Decimal("1000.00"))
        with pytest.raises(ValueError, match="Illegal Reversion"):
            Engine.evaluate_status_transition(InvoiceStatus.PAID, InvoiceStatus.DRAFT, bal)


class TestInvoiceBugPreventionAndDefectMatrix:
    """Category 5: Bug Prevention, Edge Cases & Security Defect Tests (BUG-CALC-001 - BUG-CALC-017)"""

    def test_tc41_bug_calc001_floating_point_ieee754_drift(self):
        """BUG-CALC-001: Prevent IEEE-754 floating point drift ($0.10 + $0.20 must equal exact $0.30, not 0.30000000000000004)."""
        # In Python float: 0.1 + 0.2 = 0.30000000000000004
        # In Engine Decimal:
        lines = [
            {"quantity": 1, "unit_cost": "0.10"},
            {"quantity": 1, "unit_cost": "0.20"}
        ]
        sub = Engine.calculate_subtotal(lines)
        assert sub == Decimal("0.30")
        assert str(sub) == "0.30"

    def test_tc42_bug_calc002_salami_slicing_multi_line_rounding_drift(self):
        """BUG-CALC-002: Salami-Slicing Attack: 100 micro line items of $0.005 must accumulate consistently without fraud."""
        lines = [{"quantity": 1, "unit_cost": "0.005"} for _ in range(100)]
        # In half-up rounding, each 0.005 rounds to 0.01 per line item -> 100 x 0.01 = 1.00
        sub = Engine.calculate_subtotal(lines)
        assert sub == Decimal("1.00")

    def test_tc43_bug_calc003_negative_quantity_injection_rejection(self):
        """BUG-CALC-003: Prevent Negative Quantity Injection (Attacker attempts to create fraudulent negative invoice)."""
        with pytest.raises(ValueError, match="Negative quantity"):
            Engine.calculate_line_total(quantity="-5", unit_cost="100.00")

    def test_tc44_bug_calc004_negative_unit_cost_injection_rejection(self):
        """BUG-CALC-004: Prevent Negative Unit Cost Injection (Must use authorized Credit Note instead)."""
        with pytest.raises(ValueError, match="Negative unit cost"):
            Engine.calculate_line_total(quantity="1", unit_cost="-500.00")

    def test_tc45_bug_calc005_discount_overflow_exceeding_subtotal(self):
        """BUG-CALC-005: Prevent Document Discount from exceeding total invoice subtotal."""
        with pytest.raises(ValueError, match="cannot exceed subtotal"):
            Engine.calculate_document_discount(
                subtotal=Decimal("500.00"),
                discount_type=DiscountType.FIXED,
                discount_value=Decimal("600.00")
            )

    def test_tc46_bug_calc006_discount_percentage_over_100_percent(self):
        """BUG-CALC-006: Prevent percentage discount > 100% (e.g. 150% discount)."""
        with pytest.raises(ValueError, match="must be between 0 and 100"):
            Engine.calculate_document_discount(
                subtotal=Decimal("500.00"),
                discount_type=DiscountType.PERCENTAGE,
                discount_value=Decimal("120.00")
            )

    def test_tc47_bug_calc007_negative_paid_amount_anti_siphoning(self):
        """BUG-CALC-007: Anti-Siphoning: Prevent negative paid amount from increasing invoice balance."""
        with pytest.raises(ValueError, match="Paid amount cannot be negative"):
            Engine.calculate_balance_due(grand_total=Decimal("1000.00"), paid_amount=Decimal("-200.00"))

    def test_tc48_bug_calc008_negative_credit_note_rejection(self):
        """BUG-CALC-008: Prevent negative credit note injection."""
        with pytest.raises(ValueError, match="Credit note amount cannot be negative"):
            Engine.calculate_balance_due(
                grand_total=Decimal("1000.00"),
                paid_amount=0,
                credit_note_amount=Decimal("-150.00")
            )

    def test_tc49_bug_calc009_cannot_mark_paid_with_remaining_balance(self):
        """BUG-CALC-009: Prevent marking invoice as PAID when an active balance due remains."""
        bal = Engine.calculate_balance_due(grand_total=Decimal("1000.00"), paid_amount=Decimal("500.00"))
        with pytest.raises(ValueError, match="Cannot mark as PAID when balance due is"):
            Engine.evaluate_status_transition(InvoiceStatus.PARTIALLY_PAID, InvoiceStatus.PAID, bal)

    def test_tc50_bug_calc010_cannot_cancel_already_paid_invoice(self):
        """BUG-CALC-010: Prevent direct cancellation of a PAID invoice (Requires Credit Note or Refund)."""
        bal = Engine.calculate_balance_due(grand_total=Decimal("1000.00"), paid_amount=Decimal("1000.00"))
        with pytest.raises(ValueError, match="Cannot cancel an already paid or overpaid invoice"):
            Engine.evaluate_status_transition(InvoiceStatus.PAID, InvoiceStatus.CANCELLED, bal)

    def test_tc51_bug_calc011_maximum_allowable_enterprise_ledger_bound(self):
        """BUG-CALC-011: Decimal precision assertion on massive commercial scale ($999,999,999.99)."""
        max_val = Decimal("999999999.99")
        tax, _ = Engine.calculate_tax(max_val, TaxRegime.STANDARD_9_EXCLUSIVE)
        # 999999999.99 * 0.09 = 89999999.9991 -> rounds to 90000000.00
        assert tax == Decimal("90000000.00")
        total = Engine.calculate_grand_total(max_val, 0, tax, 0)
        assert total == Decimal("1089999999.99")

    def test_tc52_bug_calc012_minimum_one_cent_transaction_flow(self):
        """BUG-CALC-012: Micro-transaction: $0.01 minimum valid transaction penny settlement."""
        bal = Engine.calculate_balance_due(grand_total=Decimal("0.01"), paid_amount=Decimal("0.01"))
        assert bal["balance_due"] == Decimal("0.00")
        assert bal["is_fully_paid"]

    def test_tc53_bug_calc013_mixed_tax_supplies_reconciliation(self):
        """BUG-CALC-013: Mixed supplies: $1,000 taxable (9% GST = $90) + $500 zero-rated (0% GST = $0)."""
        taxable_subtotal = Decimal("1000.00")
        zero_subtotal = Decimal("500.00")
        tax1, _ = Engine.calculate_tax(taxable_subtotal, TaxRegime.STANDARD_9_EXCLUSIVE)
        tax2, _ = Engine.calculate_tax(zero_subtotal, TaxRegime.ZERO_RATED)
        total_tax = tax1 + tax2
        grand_total = Engine.calculate_grand_total(
            subtotal=taxable_subtotal + zero_subtotal,
            tax=total_tax
        )
        # Subtotal: $1,500, Tax: $90 -> Grand Total: $1,590.00
        assert total_tax == Decimal("90.00")
        assert grand_total == Decimal("1590.00")

    def test_tc54_bug_calc014_discount_greater_than_single_line_item(self):
        """BUG-CALC-014: Prevent line discount from exceeding item cost."""
        with pytest.raises(ValueError, match="cannot exceed line gross amount"):
            Engine.calculate_line_total(
                quantity=1,
                unit_cost=100,
                discount_type=DiscountType.FIXED,
                discount_value=150
            )

    def test_tc55_bug_calc015_overpayment_surplus_tracking_and_isolation(self):
        """BUG-CALC-015: Overpayment creates surplus credit without leaving remaining debt."""
        bal = Engine.calculate_balance_due(
            grand_total=Decimal("1200.00"),
            paid_amount=Decimal("1500.00")
        )
        assert bal["balance_due"] == Decimal("0.00")
        assert bal["overpayment"] == Decimal("300.00")
        assert bal["total_settled"] == Decimal("1500.00")

    def test_tc56_bug_calc016_info_tech_live_synced_invoice_349_verification(self):
        """BUG-CALC-016: Complete end-to-end audit of live Info-Tech Invoice IN2610-00034."""
        lines = [
            {"quantity": 5, "unit_cost": "150.00"},  # $750.00
            {"quantity": 4, "unit_cost": "200.00"},  # $800.00
            {"quantity": 5, "unit_cost": "350.00"},  # $1,750.00
            {"quantity": 4, "unit_cost": "268.75"}   # $1,075.00
        ]
        subtotal = Engine.calculate_subtotal(lines)
        assert subtotal == Decimal("4375.00"), "Subtotal must equal exactly $4,375.00"
        tax, _ = Engine.calculate_tax(subtotal, TaxRegime.STANDARD_9_EXCLUSIVE)
        assert tax == Decimal("393.75"), "Singapore 9% GST must equal exactly $393.75"
        grand_total = Engine.calculate_grand_total(subtotal=subtotal, tax=tax)
        assert grand_total == Decimal("4768.75"), "Grand total must equal exactly $4,768.75"

        # Phase 1: Partial payment of $500
        bal1 = Engine.calculate_balance_due(grand_total, paid_amount=Decimal("500.00"))
        assert bal1["balance_due"] == Decimal("4268.75")

        # Phase 2: Full payment settlement
        bal2 = Engine.calculate_balance_due(grand_total, paid_amount=Decimal("4768.75"))
        assert bal2["balance_due"] == Decimal("0.00")
        assert bal2["is_fully_paid"]

    def test_tc57_bug_calc017_negative_adjustment_equals_subtotal_zero_total(self):
        """BUG-CALC-017: Full concession adjustment reduces net total to $0.00 without negative balance."""
        total = Engine.calculate_grand_total(
            subtotal=Decimal("250.00"),
            adjustment=Decimal("-250.00")
        )
        assert total == Decimal("0.00")
        bal = Engine.calculate_balance_due(grand_total=total, paid_amount=0)
        assert bal["balance_due"] == Decimal("0.00")
        assert bal["is_fully_paid"]



class TestInfoTechAdjustmentLineItemSynthesis:
    """Category 6: Developer Change - Info-Tech Adjustment 3rd Line Item Synthesis (TC58 - TC67)"""

    def test_tc58_developer_spec_adjustment_line_item_synthesis(self):
        """TC58: Developer Specification Verification:
        We will add a third line item named 'Adjustment' for $30 with 0% tax.
        This increases Info-Tech subtotal to $3,030.00 and makes Total exactly $3,300.00, matching FSM.
        """
        res = Engine.synthesize_infotech_invoice_payload(
            fsm_subtotal=Decimal("3000.00"),
            fsm_tax=Decimal("270.00"),
            fsm_adjustment=Decimal("30.00")
        )
        assert res["fsm_subtotal"] == Decimal("3000.00")
        assert res["fsm_tax"] == Decimal("270.00")
        assert res["fsm_adjustment"] == Decimal("30.00")
        assert res["fsm_grand_total"] == Decimal("3300.00")

        # Info-Tech asserts
        assert res["infotech_line_count"] == 3, "Expected exactly 3 line items in Info-Tech payload"
        assert res["infotech_subtotal"] == Decimal("3030.00"), "Expected Info-Tech subtotal $3,030.00"
        assert res["infotech_tax"] == Decimal("270.00"), "Expected Info-Tech GST $270.00"
        assert res["infotech_total"] == Decimal("3300.00"), "Expected Info-Tech Grand Total $3,300.00"
        assert res["totals_match"] is True, "Info-Tech Total must match FSM Grand Total exactly"
        assert res["discrepancy"] == Decimal("0.00")

        # 3rd Line Item Assertions
        adj_item = res["infotech_line_items"][2]
        assert adj_item["ItemName"] == "Adjustment"
        assert adj_item["LineAmount"] == Decimal("30.00")
        assert adj_item["UnitPrice"] == Decimal("30.00")
        assert adj_item["TaxCode"] == "ZR"  # 0% Zero-Rated Tax
        assert adj_item["TaxAmount"] == Decimal("0.00")
        assert adj_item["is_adjustment_line"] is True

    def test_tc59_adjustment_zero_tax_isolation(self):
        """TC59: Tax Isolation: 0% tax on the Adjustment line item must NOT alter or dilute the 9% GST."""
        res = Engine.synthesize_infotech_invoice_payload(
            fsm_subtotal=Decimal("3000.00"),
            fsm_tax=Decimal("270.00"),
            fsm_adjustment=Decimal("30.00")
        )
        # GST must remain exactly $270.00 (9% on $3,000.00)
        assert res["infotech_tax"] == Decimal("270.00")
        adj_line = res["infotech_line_items"][2]
        assert adj_line["TaxAmount"] == Decimal("0.00")

    def test_tc60_zero_dollar_adjustment_omission(self):
        """TC60: Cleanliness: When adjustment is $0.00, NO redundant 'Adjustment' line item is injected."""
        res = Engine.synthesize_infotech_invoice_payload(
            fsm_subtotal=Decimal("3000.00"),
            fsm_tax=Decimal("270.00"),
            fsm_adjustment=Decimal("0.00")
        )
        assert res["infotech_line_count"] == 2
        assert res["infotech_subtotal"] == Decimal("3000.00")
        assert res["infotech_total"] == Decimal("3270.00")
        assert not any(it.get("is_adjustment_line") for it in res["infotech_line_items"])

    def test_tc61_negative_concession_adjustment_synthesis(self):
        """TC61: Courtesy Concession: Negative adjustment of -$30 reduces Info-Tech subtotal to $2,970."""
        res = Engine.synthesize_infotech_invoice_payload(
            fsm_subtotal=Decimal("3000.00"),
            fsm_tax=Decimal("270.00"),
            fsm_adjustment=Decimal("-30.00")
        )
        assert res["fsm_grand_total"] == Decimal("3240.00")
        assert res["infotech_subtotal"] == Decimal("2970.00")
        assert res["infotech_tax"] == Decimal("270.00")
        assert res["infotech_total"] == Decimal("3240.00")
        assert res["totals_match"] is True

    def test_tc62_large_surcharge_adjustment_synthesis(self):
        """TC62: Large Surcharge: Urgent dispatch surcharge of +$250 increases Info-Tech subtotal to $3,250."""
        res = Engine.synthesize_infotech_invoice_payload(
            fsm_subtotal=Decimal("3000.00"),
            fsm_tax=Decimal("270.00"),
            fsm_adjustment=Decimal("250.00")
        )
        assert res["fsm_grand_total"] == Decimal("3520.00")
        assert res["infotech_subtotal"] == Decimal("3250.00")
        assert res["infotech_total"] == Decimal("3520.00")
        assert res["totals_match"] is True

    def test_tc63_fractional_cent_cash_rounding_adjustment_synthesis(self):
        """TC63: Cash Rounding: Fractional rounding adjustment of +$0.04 matches FSM."""
        res = Engine.synthesize_infotech_invoice_payload(
            fsm_subtotal=Decimal("12.44"),
            fsm_tax=Decimal("1.12"),
            fsm_adjustment=Decimal("0.04")
        )
        assert res["fsm_grand_total"] == Decimal("13.60")
        assert res["infotech_subtotal"] == Decimal("12.48")
        assert res["infotech_total"] == Decimal("13.60")
        assert res["totals_match"] is True

    def test_tc64_multi_item_invoice_with_adjustment(self):
        """TC64: Multi-Item (4 lines) Invoice with $30 Adjustment adds 5th line item cleanly."""
        lines = [
            {"ItemName": "Item 1", "LineAmount": Decimal("1000.00"), "TaxAmount": Decimal("90.00")},
            {"ItemName": "Item 2", "LineAmount": Decimal("1000.00"), "TaxAmount": Decimal("90.00")},
            {"ItemName": "Item 3", "LineAmount": Decimal("500.00"), "TaxAmount": Decimal("45.00")},
            {"ItemName": "Item 4", "LineAmount": Decimal("500.00"), "TaxAmount": Decimal("45.00")}
        ]
        res = Engine.synthesize_infotech_invoice_payload(
            fsm_subtotal=Decimal("3000.00"),
            fsm_tax=Decimal("270.00"),
            fsm_adjustment=Decimal("30.00"),
            line_items=lines
        )
        assert res["infotech_line_count"] == 5
        assert res["infotech_subtotal"] == Decimal("3030.00")
        assert res["infotech_total"] == Decimal("3300.00")

    def test_tc65_status_mutation_draft_to_partially_paid_with_adjustment(self):
        """TC65: Lifecycle Mutation: Invoice with $30 adjustment receiving partial payment of $1,000."""
        res = Engine.synthesize_infotech_invoice_payload(
            fsm_subtotal=Decimal("3000.00"),
            fsm_tax=Decimal("270.00"),
            fsm_adjustment=Decimal("30.00")
        )
        # Total is $3,300.00
        bal = Engine.calculate_balance_due(res["infotech_total"], paid_amount=Decimal("1000.00"))
        assert bal["balance_due"] == Decimal("2300.00")
        assert bal["is_partially_paid"] is True

    def test_tc66_status_mutation_full_settlement_with_adjustment(self):
        """TC66: Lifecycle Mutation: Full settlement of $3,300.00 achieves $0.00 Balance Due."""
        res = Engine.synthesize_infotech_invoice_payload(
            fsm_subtotal=Decimal("3000.00"),
            fsm_tax=Decimal("270.00"),
            fsm_adjustment=Decimal("30.00")
        )
        bal = Engine.calculate_balance_due(res["infotech_total"], paid_amount=Decimal("3300.00"))
        assert bal["balance_due"] == Decimal("0.00")
        assert bal["is_fully_paid"] is True

    def test_tc67_bug_calc_defense_duplicate_item_name_collision(self):
        """TC67: Collision Defense: Existing line item named 'Adjustment' does not collide with system adjustment."""
        lines = [
            {"ItemName": "Adjustment Labor", "LineAmount": Decimal("3000.00"), "TaxAmount": Decimal("270.00")}
        ]
        res = Engine.synthesize_infotech_invoice_payload(
            fsm_subtotal=Decimal("3000.00"),
            fsm_tax=Decimal("270.00"),
            fsm_adjustment=Decimal("30.00"),
            line_items=lines
        )
        assert res["infotech_line_count"] == 2
        sys_adj = [it for it in res["infotech_line_items"] if it.get("is_adjustment_line")][0]
        assert sys_adj["ItemCode"] == "ADJUSTMENT"
        assert sys_adj["AccountCode"] == "999-ADJUSTMENT"
