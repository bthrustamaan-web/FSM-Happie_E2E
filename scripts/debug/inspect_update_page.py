import time
from playwright.sync_api import sync_playwright

def inspect_update():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state='auth_state.json')
        page = ctx.new_page()
        
        # Navigate to a fresh project create
        page.goto("https://stg-happie.businessthrust.com/admin/project/create?customer=89&property=142")
        page.wait_for_selector("input", timeout=20000)
        time.sleep(2)
        
        # Fill project name
        page.evaluate("""() => {
            const inp = Array.from(document.querySelectorAll('input')).find(i => {
                const parent = i.closest('.v-text-field') || i.parentElement;
                return parent && parent.innerText.toLowerCase().includes('project name');
            });
            if (inp) {
                inp.focus();
                inp.value = 'TEMP_TEST_PROJECT_FOR_UPDATE';
                inp.dispatchEvent(new Event('input', { bubbles: true }));
                inp.dispatchEvent(new Event('change', { bubbles: true }));
            }
        }""")
        time.sleep(1)
        
        save_btn = page.locator("button.cyan:has-text('SAVE'), button:has-text('SAVE')").locator("visible=true").first
        save_btn.click()
        page.wait_for_url(lambda u: "/project/detail/" in u, timeout=20000)
        print("Created test project at:", page.url)
        
        # Click EDIT
        edit_btn = page.locator("button:has-text('EDIT')").first
        print("EDIT button visible:", edit_btn.is_visible())
        edit_btn.click()
        page.wait_for_url(lambda u: "/update/" in u, timeout=20000)
        time.sleep(2)
        print("Now on update URL:", page.url)
        
        # Inspect all buttons on update page
        for b in page.locator("button").all():
            if b.is_visible():
                print("UPDATE PAGE BTN:", b.inner_text().strip().replace('\n', ' '), "| class:", b.get_attribute("class"), "| disabled:", b.get_attribute("disabled"))
        
        page.screenshot(path="screenshots/debug_update_page.png")
        browser.close()

if __name__ == "__main__":
    inspect_update()

