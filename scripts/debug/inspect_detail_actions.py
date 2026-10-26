import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from playwright.sync_api import sync_playwright

def inspect_detail_actions():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state="auth_state.json")
        page = ctx.new_page()
        page.goto("https://stg-happie.businessthrust.com/admin/payment?status=all")
        page.wait_for_selector(".v-data-table__tr, tbody tr", timeout=20000)
        time.sleep(2)
        
        # Click row 4: PYMT0227
        rows = page.locator(".v-data-table__tr, tbody tr").all()
        rows[3].locator(".custom-barcode, a, .v-chip, span").first.click()
        time.sleep(3)
        
        print("Detail URL:", page.url)
        
        # Check all buttons on detail page
        for b in page.locator("button, a.v-btn").all():
            if b.is_visible() and b.inner_text().strip():
                print("Detail visible button:", b.inner_text().strip().replace("\n", " "), "| class:", b.get_attribute("class"))
                
        # Check links on detail page
        invoice_link = page.locator("a:has-text('IN2610-00024')").first
        print("Invoice link count:", invoice_link.count(), "visible:", invoice_link.is_visible() if invoice_link.count() > 0 else False)
        if invoice_link.count() > 0 and invoice_link.is_visible():
            print("Invoice link href:", invoice_link.get_attribute("href"))
            
        browser.close()

if __name__ == "__main__":
    inspect_detail_actions()

