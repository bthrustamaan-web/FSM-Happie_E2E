import time
from playwright.sync_api import sync_playwright

def dump():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state='auth_state.json')
        page = ctx.new_page()
        page.goto("https://stg-happie.businessthrust.com/admin/project?status=all")
        page.wait_for_selector(".v-data-table__tr, tbody tr", timeout=20000)
        time.sleep(2)
        
        btn = page.locator("button.custom-btn-color:has-text('CREATE')").first
        btn.click()
        page.wait_for_selector(".v-dialog--active", timeout=15000)
        time.sleep(3)
        
        dialog = page.locator(".v-dialog--active").last
        with open("screenshots/dialog_dump.html", "w", encoding="utf-8") as f:
            f.write(dialog.inner_html())
        print("HTML written, size:", len(dialog.inner_html()))
        browser.close()

if __name__ == "__main__":
    dump()

