import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from playwright.sync_api import sync_playwright

def inspect_payment_statuses():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state="auth_state.json")
        page = ctx.new_page()
        page.goto("https://stg-happie.businessthrust.com/admin/payment?status=all")
        page.wait_for_selector(".v-data-table__tr, tbody tr", timeout=20000)
        time.sleep(2)
        
        # Check tabs / filters on payment page
        tabs = [t.inner_text().strip().replace('\n', ' ') for t in page.locator(".v-tab, .filter-tab, button.btn-tab").all() if t.is_visible()]
        print("Payment Page Tabs/Filters:", tabs)
        
        # Check chips or status badges in table
        chips = [c.inner_text().strip() for c in page.locator(".v-chip").all() if c.is_visible()]
        print("Visible chips:", set(chips[:20]))
        
        # Check any dropdown filters (e.g. Status filter, Payment mode filter, Date filter)
        dropdowns = [d.inner_text().strip().replace('\n', ' ') for d in page.locator(".v-select, .v-autocomplete, .filter-select").all() if d.is_visible()]
        print("Visible dropdowns/filters:", dropdowns)
        
        browser.close()

if __name__ == "__main__":
    inspect_payment_statuses()

