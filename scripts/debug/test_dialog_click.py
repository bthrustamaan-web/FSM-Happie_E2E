import time
from playwright.sync_api import sync_playwright

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state='auth_state.json')
        page = ctx.new_page()
        page.goto('https://stg-happie.businessthrust.com/admin/project?status=all')
        page.wait_for_selector('.v-data-table__tr, tbody tr', timeout=20000)
        time.sleep(2)
        
        btn = page.locator("button.custom-btn-color:has-text('CREATE'), button:has-text('CREATE')").first
        btn.click()
        time.sleep(3)
        
        d = page.locator(".customer-dialog:visible")
        print("Customer dialog count:", d.count())
        if d.count() > 0:
            print("Dialog HTML snippet:\n", d.inner_html()[:600])
            cards = d.locator(".v-card, .v-data-table tr, tr, .v-list-item").all()
            print("Items count in dialog:", len(cards))
            for i, c in enumerate(cards[:5]):
                txt = c.inner_text().strip().replace('\n', ' ')
                print(f"Item {i}: tag={c.evaluate('el => el.tagName')}, class={c.get_attribute('class')}, text={txt[:70]}")
        browser.close()

if __name__ == '__main__':
    run()

