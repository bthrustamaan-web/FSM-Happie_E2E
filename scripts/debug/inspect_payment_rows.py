import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from playwright.sync_api import sync_playwright

def inspect():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state="auth_state.json")
        page = ctx.new_page()
        page.goto("https://stg-happie.businessthrust.com/admin/payment?status=all")
        time.sleep(3)
        
        # Check all inputs
        for inp in page.locator("input").all():
            if inp.is_visible():
                print("Visible input:", inp.get_attribute("placeholder"), "| id:", inp.get_attribute("id"), "| class:", inp.get_attribute("class"))
                
        # Print all 10 rows in full detail
        rows = page.locator(".v-data-table__tr, tbody tr").all()
        print(f"\n--- Total Rows on Page 1: {len(rows)} ---")
        for i, r in enumerate(rows):
            print(f"\n[ROW {i+1}]")
            for td in r.locator("td").all():
                print("  td:", td.inner_text().strip().replace("\n", " | "))
                
        # Now click into Row 4 (which is SG_INV_CORP_98612D)
        print("\nClicking into Row 4...")
        row_4_link = rows[3].locator(".custom-barcode, a, .v-chip, span").first
        print("Clicking element:", row_4_link.inner_text())
        row_4_link.click()
        time.sleep(3)
        
        print("\n--- Detail View After Click ---")
        print("URL:", page.url)
        page.screenshot(path="screenshots/payment_detail_row4.png")
        print("Page Body Text:\n", page.locator("body").inner_text()[:1500])
        
        browser.close()

if __name__ == "__main__":
    inspect()

