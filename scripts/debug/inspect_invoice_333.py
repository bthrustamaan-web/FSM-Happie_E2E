from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(storage_state="auth_state.json")
    page.goto("https://stg-happie.businessthrust.com/admin/invoice/detail/333", wait_until="domcontentloaded")
    page.wait_for_timeout(3500)
    
    print("Invoice 333 URL:", page.url)
    chips = [c.strip() for c in page.locator(".v-chip").all_inner_texts() if c.strip()]
    print("Chips on 333:", chips)
    
    btns = [b.strip() for b in page.locator("button, a.v-btn").all_inner_texts() if b.strip()]
    print("Buttons on 333:", btns)
    
    more_btn = page.locator("button:has-text('MORE...'), button:has-text('More')").first
    if more_btn.count() > 0:
        more_btn.click()
        page.wait_for_timeout(1000)
        items = [i.strip() for i in page.locator(".menuable__content__active .v-list-item, .v-menu__content--active .v-list-item").all_inner_texts() if i.strip()]
        print("MORE... menu items on 333:", items)

    browser.close()

