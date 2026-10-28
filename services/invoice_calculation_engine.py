"""
Invoice Financial Calculation Engine & State Machine
===================================================
Penny-accurate, Decimal-based financial calculation engine for Happie FSM & Info-Tech Accounting.
Provides strict mathematical verification for:
1. Line Item Subtotals (Quantity x Unit Price - Line Discount)
2. Document-Level Overall Discounts (Percentage vs Fixed)
3. Singapore GST (9%) Calculation (Tax Exclusive, Tax Inclusive, Zero-Rated, Exempt)
4. Surcharges & Concessions Adjustments (+ / -)
5. Grand Total Derivation
6. Status-Driven Calculation Mutability & Balance Due Lifecycle (DRAFT, SENT, PARTIALLY PAID, PAID, OVERPAYMENT, CREDIT NOTE APPLIED, BAD DEBT, CANCELLED)
7. Financial Security & Bug Protections (Negative Quantity, Discount Overflow, Salami-Slicing, Reversion Attacks)
"""

from decimal import Decimal, ROUND_HALF_UP, ROUND_FLOOR
from typing import Dict, Any, List, Optional, Tuple
from enum import Enum


class TaxRegime(Enum):
    STANDARD_9_EXCLUSIVE = "STANDARD_9_EXCLUSIVE"  # Singapore GST 9% added on top
    STANDARD_9_INCLUSIVE = "STANDARD_9_INCLUSIVE"  # Singapore GST 9% included in price
    ZERO_RATED = "ZERO_RATED"                      # 0% GST (Exports, International Freight)
    EXEMPT = "EXEMPT"                              # Out-of-Scope / Exempt (No GST)


class DiscountType(Enum):
    NONE = "NONE"
    PERCENTAGE = "PERCENTAGE"
    FIXED = "FIXED"


class InvoiceStatus(Enum):
    DRAFT = "DRAFT"
    SENT = "SENT"
    PARTIALLY_PAID = "PARTIALLY PAID"
    PAID = "PAID"
    OVERPAYMENT = "OVERPAYMENT"
    CREDIT_NOTE_APPLIED = "CREDIT NOTE APPLIED"
    BAD_DEBT = "BAD DEBT"
    CANCELLED = "CANCELLED"
    CLOSED = "CLOSED"


def to_decimal(val: Any) -> Decimal:
    """Converts int, float, str, or Decimal into a 2-decimal rounded financial Decimal."""
    if val is None:
        return Decimal("0.00")
    if isinstance(val, Decimal):
        return val
    try:
        return Decimal(str(val))
    except Exception as e:
        raise ValueError(f"Cannot convert '{val}' to Decimal: {e}")


def round_currency(val: Decimal) -> Decimal:
    """Rounds to 2 decimal places using standard banking/commercial ROUND_HALF_UP."""
    return val.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


class InvoiceCalculationEngine:
    """Core financial calculation engine matching Singapore IRAS & FSM specifications."""

    GST_RATE = Decimal("0.09")  # Singapore GST 9.00%

    @classmethod
    def calculate_line_total(
        cls,
        quantity: Any,
        unit_cost: Any,
        discount_type: DiscountType = DiscountType.NONE,
        discount_value: Any = 0
    ) -> Dict[str, Decimal]:
        """
        Calculates line total:
        Gross = Quantity * Unit Cost
        Line Discount = (Gross * DiscPct / 100) or Fixed Disc
        Net Line Total = Gross - Line Discount
        """
        qty = to_decimal(quantity)
        cost = to_decimal(unit_cost)
        disc_val = to_decimal(discount_value)

        # Defensive bounds
        if qty < Decimal("0.00"):
            raise ValueError(f"Negative quantity '{qty}' is illegal in sales invoices.")
        if cost < Decimal("0.00"):
            raise ValueError(f"Negative unit cost '{cost}' is illegal; use Credit Note instead.")

        gross = round_currency(qty * cost)

        if discount_type == DiscountType.PERCENTAGE:
            if disc_val < Decimal("0.00") or disc_val > Decimal("100.00"):
                raise ValueError(f"Percentage discount must be between 0 and 100, got: {disc_val}")
            discount_amount = round_currency((gross * disc_val) / Decimal("100.00"))
        elif discount_type == DiscountType.FIXED:
            if disc_val < Decimal("0.00"):
                raise ValueError(f"Fixed discount cannot be negative, got: {disc_val}")
            if disc_val > gross:
                raise ValueError(f"Line discount (${disc_val}) cannot exceed line gross amount (${gross}).")
            discount_amount = round_currency(disc_val)
        else:
            discount_amount = Decimal("0.00")

        net_total = round_currency(gross - discount_amount)
        return {
            "quantity": qty,
            "unit_cost": cost,
            "gross": gross,
            "discount": discount_amount,
            "net": net_total
        }

    @classmethod
    def calculate_subtotal(cls, lines: List[Dict[str, Any]]) -> Decimal:
        """Sums the net amounts of all valid active line items."""
        subtotal = Decimal("0.00")
        for line in lines:
            # Skip excluded line types (e.g., Asset header lines, commentary/note lines)
            if line.get("is_excluded_from_total", False) or line.get("type") in ["Header", "Note", "AssetOnly"]:
                continue
            
            calc = cls.calculate_line_total(
                quantity=line.get("quantity", 1),
                unit_cost=line.get("unit_cost", 0),
                discount_type=line.get("discount_type", DiscountType.NONE),
                discount_value=line.get("discount_value", 0)
            )
            subtotal += calc["net"]

        return round_currency(subtotal)

    @classmethod
    def calculate_document_discount(
        cls,
        subtotal: Decimal,
        discount_type: DiscountType = DiscountType.NONE,
        discount_value: Any = 0
    ) -> Decimal:
        """Calculates document-level overall discount."""
        sub = to_decimal(subtotal)
        val = to_decimal(discount_value)

        if discount_type == DiscountType.PERCENTAGE:
            if val < Decimal("0.00") or val > Decimal("100.00"):
                raise ValueError(f"Document discount percentage must be between 0 and 100: {val}")
            return round_currency((sub * val) / Decimal("100.00"))
        elif discount_type == DiscountType.FIXED:
            if val < Decimal("0.00"):
                raise ValueError("Fixed document discount cannot be negative.")
            if val > sub:
                raise ValueError(f"Document discount (${val}) cannot exceed subtotal (${sub}).")
            return round_currency(val)
        return Decimal("0.00")

    @classmethod
    def calculate_tax(
        cls,
        taxable_amount: Decimal,
        regime: TaxRegime = TaxRegime.STANDARD_9_EXCLUSIVE
    ) -> Tuple[Decimal, Decimal]:
        """
        Calculates GST Tax and effective Subtotal.
        Returns: (tax_amount, net_taxable_subtotal)
        """
        amt = to_decimal(taxable_amount)
        if amt < Decimal("0.00"):
            raise ValueError("Taxable amount cannot be negative.")

        if regime == TaxRegime.STANDARD_9_EXCLUSIVE:
            # Net = amt, Tax = amt * 9%
            tax = round_currency(amt * cls.GST_RATE)
            return tax, amt
        elif regime == TaxRegime.STANDARD_9_INCLUSIVE:
            # Gross = amt = Net * 1.09 -> Net = Gross / 1.09, Tax = Gross - Net
            net = (amt / Decimal("1.09")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            tax = round_currency(amt - net)
            return tax, net
        elif regime in [TaxRegime.ZERO_RATED, TaxRegime.EXEMPT]:
            return Decimal("0.00"), amt
        else:
            raise ValueError(f"Unsupported tax regime: {regime}")

    @classmethod
    def calculate_grand_total(
        cls,
        subtotal: Any,
        overall_discount: Any = 0,
        tax: Any = 0,
        adjustment: Any = 0
    ) -> Decimal:
        """
        Grand Total = Subtotal - Discount + Tax + Adjustment
        Note: Adjustment can be positive (surcharge) or negative (concession).
        """
        sub = to_decimal(subtotal)
        disc = to_decimal(overall_discount)
        tx = to_decimal(tax)
        adj = to_decimal(adjustment)

        total = sub - disc + tx + adj
        if total < Decimal("0.00"):
            raise ValueError(f"Resulting Grand Total (${total}) cannot be negative. Issue a Credit Note instead.")
        return round_currency(total)

    @classmethod
    def calculate_balance_due(
        cls,
        grand_total: Any,
        paid_amount: Any = 0,
        credit_note_amount: Any = 0
    ) -> Dict[str, Any]:
        """
        Calculates remaining balance due and overpayment:
        Deductions = Paid Amount + Credit Note Amount
        If Deductions < Grand Total: Balance Due = Grand Total - Deductions, Overpayment = 0
        If Deductions == Grand Total: Balance Due = 0, Overpayment = 0 (Fully Settled)
        If Deductions > Grand Total: Balance Due = 0, Overpayment = Deductions - Grand Total
        """
        tot = to_decimal(grand_total)
        paid = to_decimal(paid_amount)
        cr = to_decimal(credit_note_amount)

        if paid < Decimal("0.00"):
            raise ValueError("Paid amount cannot be negative.")
        if cr < Decimal("0.00"):
            raise ValueError("Credit note amount cannot be negative.")

        deductions = paid + cr
        if deductions <= tot:
            balance = round_currency(tot - deductions)
            overpayment = Decimal("0.00")
        else:
            balance = Decimal("0.00")
            overpayment = round_currency(deductions - tot)

        return {
            "grand_total": round_currency(tot),
            "paid_amount": round_currency(paid),
            "credit_note_amount": round_currency(cr),
            "total_settled": round_currency(deductions),
            "balance_due": balance,
            "overpayment": overpayment,
            "is_fully_paid": (balance == Decimal("0.00") and deductions >= tot),
            "is_partially_paid": (Decimal("0.00") < paid < tot and balance > Decimal("0.00")),
            "is_overpayment": (overpayment > Decimal("0.00"))
        }

    @classmethod
    def evaluate_status_transition(
        cls,
        current_status: InvoiceStatus,
        new_status: InvoiceStatus,
        financial_state: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Enforces business rules and calculation mutations when transitioning between statuses.
        Returns the updated financial state or raises a ValueError if invalid.
        """
        balance = financial_state.get("balance_due", Decimal("0.00"))
        grand_total = financial_state.get("grand_total", Decimal("0.00"))
        paid = financial_state.get("paid_amount", Decimal("0.00"))

        # Rule 1: Anti-fraud / Reversion Lock: Cannot move from PAID back to DRAFT
        if current_status == InvoiceStatus.PAID and new_status == InvoiceStatus.DRAFT:
            raise ValueError("Illegal Reversion: An invoice in PAID status cannot be reverted to DRAFT.")

        # Rule 2: Cannot transition to PAID if balance_due > 0
        if new_status == InvoiceStatus.PAID and balance > Decimal("0.00"):
            raise ValueError(f"Cannot mark as PAID when balance due is ${balance}. Settle full amount first.")

        # Rule 3: CANCELLED / VOID status clears active balance due and recognition
        if new_status == InvoiceStatus.CANCELLED:
            if current_status in [InvoiceStatus.PAID, InvoiceStatus.OVERPAYMENT]:
                raise ValueError("Cannot cancel an already paid or overpaid invoice without issuing a Refund or Credit Note.")
            return {
                **financial_state,
                "status": InvoiceStatus.CANCELLED,
                "balance_due": Decimal("0.00"),
                "recognized_revenue": Decimal("0.00")
            }

        # Rule 4: BAD DEBT status moves remaining balance to uncollectible write-off
        if new_status == InvoiceStatus.BAD_DEBT:
            return {
                **financial_state,
                "status": InvoiceStatus.BAD_DEBT,
                "bad_debt_write_off": balance,
                "balance_due": Decimal("0.00")
            }

        # Rule 5: Normal progression
        return {
            **financial_state,
            "status": new_status
        }

    @classmethod
    def synthesize_infotech_invoice_payload(
        cls,
        fsm_subtotal: Any,
        fsm_tax: Any,
        fsm_adjustment: Any = 0,
        line_items: Optional[List[Dict[str, Any]]] = None,
        invoice_no: str = "IN-SYNTHETIC"
    ) -> Dict[str, Any]:
        """
        Developer Architectural Solution:
        FSM has header-level Adjustment ($30 with 0% tax).
        Info-Tech lacks header adjustment and derives totals strictly from LineItems.
        We synthesize a 3rd line item named 'Adjustment' for $30 with 0% tax.
        This increases the Info-Tech subtotal to (Subtotal + Adjustment = $3,030.00)
        and makes the Info-Tech Total exactly ($3,300.00), perfectly matching FSM.
        """
        sub = to_decimal(fsm_subtotal)
        tx = to_decimal(fsm_tax)
        adj = to_decimal(fsm_adjustment)

        fsm_grand_total = round_currency(sub + tx + adj)

        # Clone or initialize lines
        if line_items:
            lines = [dict(it) for it in line_items]
        else:
            half_sub = round_currency(sub / Decimal("2.00"))
            other_half = round_currency(sub - half_sub)
            half_tx = round_currency(tx / Decimal("2.00"))
            other_tx = round_currency(tx - half_tx)
            lines = [
                {"ItemCode": "PRD-LINE-1", "ItemName": "Commercial Equipment", "Quantity": Decimal("1.00"), "UnitPrice": half_sub, "LineAmount": half_sub, "TaxCode": "SR", "TaxAmount": half_tx},
                {"ItemCode": "SRV-LINE-2", "ItemName": "Technical Engineering Service", "Quantity": Decimal("1.00"), "UnitPrice": other_half, "LineAmount": other_half, "TaxCode": "SR", "TaxAmount": other_tx}
            ]

        infotech_lines = [dict(it) for it in lines]

        # Developer change: Inject 'Adjustment' line item if adjustment != 0
        if adj != Decimal("0.00"):
            adj_line = {
                "ItemCode": "ADJUSTMENT",
                "ItemName": "Adjustment",
                "Description": "Adjustment",
                "Quantity": Decimal("1.00"),
                "UnitPrice": adj,
                "LineAmount": adj,
                "TaxCode": "ZR",  # 0% Zero-Rated Tax
                "TaxAmount": Decimal("0.00"),
                "AccountCode": "999-ADJUSTMENT",
                "is_adjustment_line": True
            }
            infotech_lines.append(adj_line)

        # Calculate Info-Tech totals from line items
        infotech_subtotal = round_currency(sum(to_decimal(it.get("LineAmount", 0)) for it in infotech_lines))
        infotech_tax = round_currency(sum(to_decimal(it.get("TaxAmount", 0)) for it in infotech_lines))
        infotech_total = round_currency(infotech_subtotal + infotech_tax)

        return {
            "invoice_no": invoice_no,
            "fsm_subtotal": sub,
            "fsm_tax": tx,
            "fsm_adjustment": adj,
            "fsm_grand_total": fsm_grand_total,
            "infotech_line_items": infotech_lines,
            "infotech_line_count": len(infotech_lines),
            "infotech_subtotal": infotech_subtotal,
            "infotech_tax": infotech_tax,
            "infotech_total": infotech_total,
            "totals_match": (infotech_total == fsm_grand_total),
            "discrepancy": round_currency(infotech_total - fsm_grand_total)
        }

