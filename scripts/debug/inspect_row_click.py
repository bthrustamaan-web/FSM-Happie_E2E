from playwright.sync_api import sync_playwright

def inspect():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state='auth_state.json')
        page = ctx.new_page()
        page.goto('https://stg-happie.businessthrust.com/admin/payment?status=all')
        page.wait_for_timeout(2000)
        row = page.locator("tbody tr:has-text('PYMT0225')").first
        print('Row text:', row.inner_text().replace('\n', ' | '))
        for i, el in enumerate(row.locator('.custom-barcode, a, .v-chip, span').all()):
            print(f"El {i}: tag={el.evaluate('e => e.tagName')}, class={el.get_attribute('class')}, text='{el.inner_text().strip()}'")
        browser.close()

if __name__ == '__main__':
    inspect()

