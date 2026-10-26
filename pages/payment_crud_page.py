"""
Payment CRUD & Relational Lifecycle Page Object Module
=====================================================
Encapsulates UI interactions for the Payment Module:
- Main Payment List Table (/admin/payment?status=all)
- Search & Filter by Payment Barcode (#PYMT...)
- Extraction of Payment Table Rows (Payment #, Date, Customer Info, Invoice, Mode, Amount)
- Payment Detail View Navigation & Inspection (Invoice Binding, Transaction ID, Notes, Amounts)
- Cross-Verification with Invoice Module Payments
"""

import time
import re
from typing import Dict, Any, List, Optional
from playwright.sync_api import Page
from pages.base_page import BasePage
from config.settings import settings


class PaymentCRUDPage(BasePage):
    """Page object for Payment list and detail views."""

    def __init__(self, page: Page):
        super().__init__(page)

    def navigate_list(self, status: str = "all"):
        """Navigates to the main Payment list view."""
        url = f"{settings.BASE_URL}/admin/payment?status={status}"
        self.navigate_to(url)
        self.page.wait_for_selector(".v-data-table__tr, tbody tr", timeout=25000)
        self.wait_for_seconds(1.5)
        print(f"[PaymentCRUDPage] Navigated to Payment list: {self.page.url}")

    def get_table_headers(self) -> List[str]:
        """Extracts visible column headers from the payment table."""
        headers = [h.inner_text().strip().replace("\n", " ") for h in self.page.locator("th, .v-data-table-header th").all() if h.is_visible()]
        return headers

    def search_payment(self, query: str) -> List[Dict[str, Any]]:
        """
        Fills search query into the search input and presses Enter.
        Returns parsed rows matching the query.
        """
        search_inp = self.page.locator("input[placeholder*='Search Payment'], input#input-167").first
        search_inp.wait_for(state="visible", timeout=15000)
        search_inp.fill(query)
        search_inp.press("Enter")
        self.wait_for_seconds(2.5)
        self.take_screenshot(f"payment_search_{query.replace('#', '')}")
        return self.get_table_rows()

    def get_table_rows(self) -> List[Dict[str, Any]]:
        """Extracts structured payment rows from the current table page."""
        rows = []
        row_elements = self.page.locator(".v-data-table__tr, tbody tr").all()
        for r in row_elements:
            txt = r.inner_text().strip()
            if "no payment at the moment" in txt.lower():
                continue
            tds = r.locator("td").all()
            if len(tds) >= 6:
                payment_no = tds[0].inner_text().strip()
                date_txt = tds[1].inner_text().strip()
                customer_info = tds[2].inner_text().strip()
                invoice_no = tds[3].inner_text().strip()
                payment_mode = tds[4].inner_text().strip()
                amount_txt = tds[5].inner_text().strip()
                
                rows.append({
                    "payment_no": payment_no,
                    "date": date_txt,
                    "customer_info": customer_info,
                    "invoice_no": invoice_no,
                    "payment_mode": payment_mode,
                    "amount": amount_txt,
                    "raw": txt
                })
        return rows

    def open_payment_detail(self, payment_barcode: str) -> Dict[str, Any]:
        """
        Clicks on a payment barcode from the table and inspects its detail view.
        """
        target = self.page.locator(f"tbody tr:has-text('{payment_barcode}')").locator(".custom-barcode, a, .v-chip, span").first
        target.wait_for(state="visible", timeout=15000)
        target.click()

        # Wait for detail view to load
        try:
            self.page.wait_for_selector("button:has-text('BACK'), a:has-text('BACK')", timeout=10000)
        except Exception:
            pass
        self.wait_for_seconds(2.5)
        self.take_screenshot(f"payment_detail_{payment_barcode}")
        return self.get_detail_data()

    def get_detail_data(self) -> Dict[str, Any]:
        """
        Extracts structured fields from the active Payment Detail view:
        - Payment Barcode
        - Payment Mode
        - Customer Info (Name, Address, Contact)
        - Invoice Link & Amount
        - Amount Received
        - Transaction ID
        - Notes
        """
        body_text = self.page.locator("body").inner_text()

        # Payment Barcode (PYMT followed by digits)
        barcode_match = re.search(r"\b(PYMT\d+)\b", body_text)
        payment_no = barcode_match.group(1) if barcode_match else ""

        # Payment Mode
        mode_match = re.search(r"Payment due\s+([^\n\r]+)", body_text)
        payment_mode = mode_match.group(1).strip() if mode_match else ""

        # Invoice Barcode
        inv_match = re.search(r"INVOICE\s*#\s+([A-Z0-9\-]+)|\b(IN\d{4}-\d+)\b", body_text)
        invoice_no = (inv_match.group(1) or inv_match.group(2)) if inv_match else ""

        # Invoice Total Amount
        inv_amount_match = re.search(r"INVOICE AMOUNT\s+\$?\s*([\d,]+\.?\d*)", body_text)
        invoice_total = inv_amount_match.group(1) if inv_amount_match else "0.00"

        # Amount Received
        received_match = re.search(r"AMOUNT RECEIVED\s+\$?\s*([\d,]+\.?\d*)", body_text)
        amount_received = received_match.group(1) if received_match else "0.00"

        # Transaction ID
        txn_match = re.search(r"BANK\s*/\s*ORDER TRANSACTION ID\s+([^\n\r]+)", body_text)
        txn_id = txn_match.group(1).strip() if txn_match else ""

        # Note
        note_match = re.search(r"Note\s+([^\n\r]+)", body_text)
        note = note_match.group(1).strip() if note_match else ""

        # Invoice Link href
        inv_link = self.page.locator(f"a:has-text('{invoice_no}')").first if invoice_no else None
        has_inv_link = inv_link.count() > 0 if inv_link else False
        inv_href = inv_link.get_attribute("href") if has_inv_link else ""

        data = {
            "payment_no": payment_no,
            "payment_mode": payment_mode,
            "invoice_no": invoice_no,
            "invoice_total": invoice_total,
            "amount_received": amount_received,
            "transaction_id": txn_id,
            "note": note,
            "has_invoice_link": has_inv_link,
            "invoice_href": inv_href,
            "body_snippet": body_text[:800]
        }
        print(f"[PaymentCRUDPage] Detail extracted: Payment={payment_no}, Mode={payment_mode}, Invoice={invoice_no}, Received=${amount_received}, Txn={txn_id}")
        return data

    def click_back_to_list(self):
        """Clicks BACK button on detail view to return to table."""
        back_btn = self.page.locator("button:has-text('BACK'), a:has-text('BACK')").first
        if back_btn.count() > 0 and back_btn.is_visible():
            back_btn.click()
            self.page.wait_for_selector(".v-data-table__tr, tbody tr", timeout=20000)
            self.wait_for_seconds(1)
            print("[PaymentCRUDPage] Clicked BACK, returned to Payment list.")

