from playwright.sync_api import sync_playwright

def test_modal_click():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(storage_state='auth_state.json')
        page = context.new_page()
        page.goto('https://stg-happie.businessthrust.com/admin/project?status=all')
        page.wait_for_timeout(4000)
        
        info = page.evaluate("""() => {
            const btns = Array.from(document.querySelectorAll('button')).map((b, idx) => ({
                idx,
                text: b.innerText,
                cls: b.className
            }));
            return btns;
        }""")
        print("ALL BUTTONS:", info)
        
        target = page.locator("button.custom-btn-color").first
        print("TARGET LOCATOR COUNT:", target.count())
        target.click()
        page.wait_for_timeout(2000)
        print("AFTER CLICK - DIALOG COUNT:", page.locator(".v-dialog--active").count())
        print("AFTER CLICK - ALL DIALOGS:", page.locator(".v-dialog").count())
        
        browser.close()

if __name__ == "__main__":
    test_modal_click()
