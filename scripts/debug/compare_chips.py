from playwright.sync_api import sync_playwright

def compare():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state='auth_state.json')
        page = ctx.new_page()
        page.goto('https://stg-happie.businessthrust.com/admin/payment?status=all')
        page.wait_for_timeout(2000)
        
        for code in ['PYMT0227', 'PYMT0226', 'PYMT0225']:
            row = page.locator(f"tbody tr:has-text('{code}')").first
            chip = row.locator(f"span.custom-barcode:has-text('{code}')").first
            print(f"{code}: class={chip.get_attribute('class')}, onclick={chip.get_attribute('onclick')}")
            # check the whole td
            td = row.locator("td").first
            print(f"{code} td html: {td.inner_html()[:200]}")
            
        browser.close()

if __name__ == '__main__':
    compare()

