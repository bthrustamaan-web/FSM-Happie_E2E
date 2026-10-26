import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from playwright.sync_api import sync_playwright

def inspect_invoice_payments():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state="auth_state.json")
        page = ctx.new_page()
        
        print("Navigating to /admin/payment?status=all...")
        page.goto("https://stg-happie.businessthrust.com/admin/payment?status=all")
        time.sleep(3)
        
        # Search for our invoice #IN2610-00024 or customer 98612D
        search_inp = page.locator("input[placeholder*='Search'], input[placeholder*='search'], input[placeholder*='Type']").first
        if search_inp.is_visible():
            print("Searching for IN2610-00024...")
            search_inp.fill("IN2610-00024")
            search_inp.press("Enter")
            time.sleep(3)
            page.screenshot(path="screenshots/payment_search_invoice.png")
            
        rows = page.locator(".v-data-table__tr, tbody tr").all()
        print(f"Rows matching IN2610-00024: {len(rows)}")
        payment_barcodes = []
        for i, r in enumerate(rows):
            txt = r.inner_text().strip().replace("\n", " | ")
            print(f"Matching Row {i+1}:\n  {txt}")
            barcode_loc = r.locator(".custom-barcode, a, .v-chip").first
            if barcode_loc.count() > 0:
                payment_barcodes.append(barcode_loc.inner_text().strip())
                
        print("Payment barcodes found:", payment_barcodes)
        
        # Now click into the first matching payment to inspect its Detail Page
        if payment_barcodes:
            print(f"\nClicking payment barcode: {payment_barcodes[0]}...")
            target_link = page.locator(f"tbody tr:has-text('{payment_barcodes[0]}')").locator(".custom-barcode, a, .v-chip").first
            target_link.click()
            time.sleep(3)
            
            print("Landed URL after clicking payment:", page.url)
            page.screenshot(path="screenshots/payment_detail_IN2610_00024.png")
            
            # Print full detail text
            detail_text = page.locator("body").inner_text()
            print("\n=== PAYMENT DETAIL PAGE EXTRACTED TEXT ===")
            print(detail_text[:1500])
            print("==========================================")
            
            # Check tabs if any
            tabs = [t.inner_text().strip() for t in page.locator(".v-tab").all() if t.is_visible()]
            print("Detail Page Tabs:", tabs)
            
            # Check for Invoice reference
            print("Contains 'IN2610-00024':", "IN2610-00024" in detail_text)
            print("Contains Customer Name:", "SG_INV_CORP_98612D" in detail_text)
            
        browser.close()

if __name__ == "__main__":
    inspect_invoice_payments()

