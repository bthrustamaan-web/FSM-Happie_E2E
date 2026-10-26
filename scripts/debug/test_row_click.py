from playwright.sync_api import sync_playwright
import time

def test_row_click():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state='auth_state.json')
        page = ctx.new_page()
        page.goto('https://stg-happie.businessthrust.com/admin/payment?status=all')
        page.wait_for_timeout(2000)
        
        row = page.locator("tbody tr:has-text('PYMT0225')").first
        
        # Click td
        td0 = row.locator("td").first
        print("Clicking td 0...")
        td0.click()
        time.sleep(2)
        print("After td0 click, body has PAYMENT DETAIL:", "PAYMENT DETAIL" in page.locator("body").inner_text())
        
        if not "PAYMENT DETAIL" in page.locator("body").inner_text():
            # Try clicking the row itself
            print("Clicking row...")
            row.click()
            time.sleep(2)
            print("After row click, body has PAYMENT DETAIL:", "PAYMENT DETAIL" in page.locator("body").inner_text())
            
        browser.close()

if __name__ == '__main__':
    test_row_click()

