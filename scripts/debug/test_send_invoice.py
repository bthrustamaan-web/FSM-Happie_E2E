from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(storage_state="auth_state.json")
    page.goto("https://stg-happie.businessthrust.com/admin/invoice/detail/333", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)
    
    more_btn = page.locator("button:has-text('MORE...'), button:has-text('More')").first
    more_btn.click()
    page.wait_for_timeout(1000)
    
    send_opt = page.locator(".menuable__content__active .v-list-item:has-text('SEND'), .v-menu__content--active .v-list-item:has-text('SEND')").first
    print("Clicking SEND option...")
    send_opt.click()
    page.wait_for_timeout(2000)
    
    dialog = page.locator(".v-dialog--active").first
    if dialog.count() > 0:
        print("Send dialog opened:", dialog.inner_text()[:300].replace("\n", " | "))
        conf = dialog.locator("button:has-text('YES'), button:has-text('CONFIRM'), button:has-text('OK'), button:has-text('SEND')").first
        if conf.count() > 0:
            print("Clicking dialog confirmation button:", conf.inner_text())
            conf.click()
            page.wait_for_timeout(3000)
            
    page.wait_for_timeout(3000)
    chips = [c.strip() for c in page.locator(".v-chip").all_inner_texts() if c.strip()]
    print("Chips after SEND:", chips)
    
    btns = [b.strip() for b in page.locator("button").all_inner_texts() if b.strip()]
    print("Buttons after SEND:", btns)

    browser.close()

