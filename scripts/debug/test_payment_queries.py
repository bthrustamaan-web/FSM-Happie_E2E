import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from playwright.sync_api import sync_playwright

def test_queries():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state="auth_state.json")
        page = ctx.new_page()
        page.goto("https://stg-happie.businessthrust.com/admin/payment?status=all")
        page.wait_for_selector(".v-data-table__tr, tbody tr", timeout=20000)
        time.sleep(2)
        
        search_input = page.locator("input[placeholder*='Search Payment'], input#input-167").first
        
        # Test 1: Search by Payment Barcode PYMT0227
        search_input.fill("PYMT0227")
        search_input.press("Enter")
        time.sleep(3)
        rows = page.locator(".v-data-table__tr, tbody tr").all()
        print(f"Results for 'PYMT0227': {len(rows)}")
        for r in rows:
            print("  ", r.inner_text().strip().replace(chr(10), " | ")[:120])
            
        # Clear search
        page.goto("https://stg-happie.businessthrust.com/admin/payment?status=all")
        page.wait_for_selector(".v-data-table__tr, tbody tr", timeout=20000)
        time.sleep(2)
        search_input = page.locator("input[placeholder*='Search Payment'], input#input-167").first
        
        # Test 2: Search by Customer Name
        search_input.fill("SG_INV_CORP_98612D")
        search_input.press("Enter")
        time.sleep(3)
        rows2 = page.locator(".v-data-table__tr, tbody tr").all()
        print(f"Results for 'SG_INV_CORP_98612D': {len(rows2)}")
        for r in rows2:
            print("  ", r.inner_text().strip().replace(chr(10), " | ")[:120])
            
        browser.close()

if __name__ == "__main__":
    test_queries()

