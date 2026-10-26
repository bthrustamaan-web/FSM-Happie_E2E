import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from playwright.sync_api import sync_playwright

def explore_payment():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state="auth_state.json")
        page = ctx.new_page()
        
        print("Navigating to /admin/payment...")
        page.goto("https://stg-happie.businessthrust.com/admin/payment")
        time.sleep(3)
        print("Landed URL:", page.url)
        
        # Take screenshot of payment list
        page.screenshot(path="screenshots/payment_main_page.png")
        
        # Check table headers
        headers = [h.inner_text().strip().replace("\n", " ") for h in page.locator("th, .v-data-table-header th").all() if h.is_visible()]
        print("Payment Table Headers:", headers)
        
        # Check first 5 rows
        rows = page.locator(".v-data-table__tr, tbody tr").all()
        print(f"Found {len(rows)} rows in Payment table")
        for i, r in enumerate(rows[:5]):
            print(f"Row {i+1}: {r.inner_text().strip().replace(chr(10), ' | ')[:120]}")
            
        # Check search input
        search_inp = page.locator("input[placeholder*='Search'], input[placeholder*='search'], input[placeholder*='Type']").first
        print("Search input found:", search_inp.count() > 0)
        
        # Check if our recent invoice #IN2610-00024 or transactions are in the table
        body_text = page.locator("body").inner_text()
        print("IN2610-00024 present in Payment table:", "IN2610-00024" in body_text)
        print("TXN-PART-1456E9 present in Payment table:", "TXN-PART-1456E9" in body_text)
        
        # If there is a clickable payment row or link to detail
        first_row_link = page.locator("tbody tr a, tbody tr span.custom-barcode, tbody tr .v-chip").first
        if first_row_link.count() > 0 and first_row_link.is_visible():
            print("First payment link text:", first_row_link.inner_text())
            first_row_link.click()
            time.sleep(3)
            print("After click URL:", page.url)
            page.screenshot(path="screenshots/payment_detail_page.png")
            print("Detail Page Title:", page.title())
            print("Detail Page Content Snippet:\n", page.locator("body").inner_text()[:600].replace("\n", " "))

        browser.close()

if __name__ == "__main__":
    explore_payment()

