from playwright.sync_api import sync_playwright
import time

def check_event():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state='auth_state.json')
        page = ctx.new_page()
        page.goto('https://stg-happie.businessthrust.com/admin/payment?status=all')
        page.wait_for_selector(".v-data-table__tr, tbody tr", timeout=20000)
        time.sleep(2)
        
        # Look at row PYMT0226 which succeeded in TC06!
        row226 = page.locator("tbody tr:has-text('PYMT0226')").first
        print("226 row visible:", row226.is_visible())
        
        # Look at row PYMT0225
        row225 = page.locator("tbody tr:has-text('PYMT0225')").first
        print("225 row visible:", row225.is_visible())
        
        # How did TC06 click 226?
        # target = self.page.locator(f"tbody tr:has-text('{payment_barcode}')").locator(".custom-barcode, a, .v-chip, span").first
        target226 = row226.locator(".custom-barcode, a, .v-chip, span").first
        print("Target 226 tag:", target226.evaluate("e => e.outerHTML")[:100])
        
        target225 = row225.locator(".custom-barcode, a, .v-chip, span").first
        print("Target 225 tag:", target225.evaluate("e => e.outerHTML")[:100])
        
        # Now click target 225 and see console/requests
        page.on("request", lambda req: print("Request:", req.url) if "/api/" in req.url else None)
        target225.click()
        time.sleep(3)
        print("After click 225 URL:", page.url)
        page.screenshot(path="screenshots/debug_click_225.png")
        print("Body snippet after click 225:\n", page.locator("body").inner_text()[:400].replace('\n', ' '))
        
        browser.close()

if __name__ == '__main__':
    check_event()

