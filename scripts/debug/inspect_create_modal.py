import time
from playwright.sync_api import sync_playwright

def inspect():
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
        
        # Print all elements containing text 'C-600' or 'Company'
        matches = dialog.locator("*:has-text('C-600')").all()
        print("Elements matching C-600:", len(matches))
        for m in matches[-3:]:
            print("Tag:", m.evaluate("el => el.tagName"), "| Class:", m.get_attribute("class"), "| Text:", m.inner_text().strip().replace(chr(10), ' ')[:60])
            
        # Try clicking the innermost element matching C-600
        if matches:
            target = matches[-1]
            print("Clicking target:", target.evaluate("el => el.outerHTML")[:100])
            target.click()
            time.sleep(3)
            print("After click, dialog text:", dialog.inner_text()[:200].replace(chr(10), ' '))
            
        browser.close()

if __name__ == "__main__":
    inspect()
