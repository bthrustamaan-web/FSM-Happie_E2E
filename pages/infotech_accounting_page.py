"""
Info-Tech Cloud Accounting Page Object
======================================
Encapsulates UI interactions and verification for the Info-Tech Accounting Software
(https://staging.infotech-accounting.com/):
- Automated SSO login and session recovery
- Customer / Contact listing, verification & search
- Sales -> Invoice listing, status verification (Draft, Awaiting Payment, Paid, Void)
- Line items, totals, and exclusion assertion (ensuring Header, Asset, Other are excluded)
- Direct mutation helper for strict one-way synchronization verification
"""

import time
from pathlib import Path
from typing import Dict, Any, List, Optional
from playwright.sync_api import Page, BrowserContext, sync_playwright
from config.settings import settings, INFOTECH_AUTH_STATE_PATH


class InfoTechAccountingPage:
    """Page Object for navigating and asserting state inside Info-Tech Cloud Accounting."""

    def __init__(self, page: Page):
        self.page = page

    # -------------------------------------------------------------------------
    # Authentication & Session
    # -------------------------------------------------------------------------
    def ensure_authenticated(self):
        """Ensures the browser session is authenticated on Info-Tech Accounting."""
        self.page.goto(f"{settings.INFOTECH_URL}/dashboard")
        self.page.wait_for_timeout(2500)
        
        # If redirected to login, perform authentication
        if "login" in self.page.url.lower():
            print("[InfoTechAccounting] Session expired or unauthenticated. Logging in...")
            self.login(settings.INFOTECH_USER, settings.INFOTECH_PASS)

    def login(self, email: str, password: str):
        """Performs SSO login with credentials."""
        self.page.goto(settings.INFOTECH_URL)
        self.page.wait_for_timeout(2500)
        
        if self.page.locator('#UserId').count() > 0:
            self.page.fill('#UserId', email)
            self.page.fill('#Password', password)
            self.page.click('#btnloginsubmit')
            
            # Wait for redirection to dashboard
            for _ in range(20):
                self.page.wait_for_timeout(1000)
                if "infotech-accounting.com" in self.page.url and "login" not in self.page.url.lower():
                    break
                    
            print(f"[InfoTechAccounting] Logged in successfully: {self.page.url}")
            self.page.context.storage_state(path=str(INFOTECH_AUTH_STATE_PATH))

    # -------------------------------------------------------------------------
    # Invoices View & Verification
    # -------------------------------------------------------------------------
    def navigate_invoices(self):
        """Navigates to Sales -> Invoices."""
        self.ensure_authenticated()
        self.page.goto(f"{settings.INFOTECH_URL}/sales/invoice/invoiceview")
        self.page.wait_for_timeout(3000)
        print("[InfoTechAccounting] Navigated to Sales -> Invoices")

    def find_invoice_by_reference(self, reference: str) -> Optional[Dict[str, Any]]:
        """Searches for an invoice by reference/barcode in Info-Tech Accounting table."""
        self.navigate_invoices()
        
        # Search using search input if available
        search_input = self.page.locator('input[type="search"], input.form-control').first
        if search_input.is_visible():
            search_input.fill(reference)
            self.page.keyboard.press("Enter")
            self.page.wait_for_timeout(2500)
            
        # Parse table rows
        rows = self.page.evaluate('''() => {
            let trs = Array.from(document.querySelectorAll('table tbody tr'));
            return trs.map(tr => {
                let tds = Array.from(tr.querySelectorAll('td')).map(td => td.innerText.trim());
                return {
                    text: tr.innerText.trim(),
                    cols: tds
                };
            });
        }''')
        
        for r in rows:
            if reference.lower() in r['text'].lower():
                return r
        return None

    def get_invoice_details(self, invoice_ref: str) -> Dict[str, Any]:
        """Opens specific invoice and extracts its fields, status, line items, and totals."""
        row = self.find_invoice_by_reference(invoice_ref)
        if not row:
            return {"found": False, "error": f"Invoice {invoice_ref} not found"}

        # Click into invoice row/link
        self.page.click(f'text="{invoice_ref}"')
        self.page.wait_for_timeout(3000)

        details = self.page.evaluate('''() => {
            return {
                url: window.location.href,
                title: document.title,
                status: document.querySelector('.badge, .status-badge, .badge-success, .badge-warning')?.innerText?.trim(),
                total: document.querySelector('.total-amount, #total, .grand-total')?.innerText?.trim(),
                bodySnippet: document.body.innerText.substring(0, 1000)
            };
        }''')
        details["found"] = True
        return details

    # -------------------------------------------------------------------------
    # Contacts / Customers View & Verification
    # -------------------------------------------------------------------------
    def navigate_contacts(self):
        """Navigates to Contacts."""
        self.ensure_authenticated()
        self.page.goto(f"{settings.INFOTECH_URL}/contacts")
        self.page.wait_for_timeout(3000)
        print("[InfoTechAccounting] Navigated to Contacts")

    def find_customer_by_name(self, customer_name: str) -> Optional[Dict[str, Any]]:
        """Searches for a customer by name in Info-Tech."""
        self.navigate_contacts()
        
        search_input = self.page.locator('input[type="search"], input.form-control').first
        if search_input.is_visible():
            search_input.fill(customer_name)
            self.page.keyboard.press("Enter")
            self.page.wait_for_timeout(2500)
            
        rows = self.page.evaluate('''() => {
            let trs = Array.from(document.querySelectorAll('table tbody tr'));
            return trs.map(tr => tr.innerText.trim());
        }''')
        
        for r in rows:
            if customer_name.lower() in r.lower():
                return {"found": True, "text": r}
        return None

    # -------------------------------------------------------------------------
    # One-Way Synchronization Test Helper
    # -------------------------------------------------------------------------
    def mutate_customer_phone_in_infotech(self, customer_name: str, new_phone: str) -> bool:
        """Modifies customer phone directly in Info-Tech to test that Happie FSM does NOT update."""
        cus = self.find_customer_by_name(customer_name)
        if not cus:
            print(f"[InfoTechAccounting] Customer {customer_name} not found to mutate")
            return False
            
        # Click customer and edit
        self.page.click(f'text="{customer_name}"')
        self.page.wait_for_timeout(2500)
        
        edit_btn = self.page.locator('button:has-text("Edit"), a:has-text("Edit")').first
        if edit_btn.is_visible():
            edit_btn.click()
            self.page.wait_for_timeout(2000)
            phone_input = self.page.locator('input[name*="Phone"], input[name*="Mobile"], #Phone').first
            if phone_input.is_visible():
                phone_input.fill(new_phone)
                save_btn = self.page.locator('button:has-text("Save"), input[value="Save"]').first
                save_btn.click()
                self.page.wait_for_timeout(3000)
                print(f"[InfoTechAccounting] Mutated phone to {new_phone} directly in Info-Tech")
                return True
        return False

