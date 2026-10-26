from playwright.sync_api import sync_playwright
import time

def check_open():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state='auth_state.json')
        page = ctx.new_page()
        page.goto('https://stg-happie.businessthrust.com/admin/payment?status=all')
        page.wait_for_timeout(2000)
        
        row = page.locator("tbody tr:has-text('PYMT0225')").first
        
        # Test 1: Click the chip with text PYMT0225
        chip = row.locator("span.custom-barcode:has-text('PYMT0225')").first
        print("Clicking chip PYMT0225...")
        chip.click()
        time.sleep(2)
        print("After chip click, URL:", page.url)
        print("Body contains 'PAYMENT DETAIL':", "PAYMENT DETAIL" in page.locator("body").inner_text())
        
        # If not, let's see action buttons in td 6
        tds = row.locator("td").all()
        print("Action td buttons count:", len(tds[6].locator("button, a").all()))
        for b in tds[6].locator("button, a").all():
            print("Action btn class:", b.get_attribute("class"), "html:", b.inner_html())
            
        browser.close()

if __name__ == '__main__':
    check_open()

