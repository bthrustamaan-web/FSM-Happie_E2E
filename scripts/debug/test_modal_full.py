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
        
        dialog_content = page.locator(".v-dialog__content--active")
        print("Dialog content count:", dialog_content.count())
        
        # Print child tags inside dialog
        cards = dialog_content.locator(".v-card, .v-list-item, tr, .v-sheet, [role='listitem']").all()
        print("Child elements count:", len(cards))
        for i, c in enumerate(cards[:8]):
            cls = c.get_attribute("class") or ""
            txt = c.inner_text().strip().replace("\n", " ")[:80]
            print(f"{i}: tag={c.evaluate('el => el.tagName')}, class={cls[:40]}, text={txt}")
            
        # Try clicking the first customer item
        clickable = dialog_content.locator(".v-sheet.cursor-pointer, .v-card.cursor-pointer, tr.v-data-table__tr, .v-card, .v-list-item").first
        print("Clicking first item:", clickable.inner_text().strip().replace("\n", " ")[:60])
        clickable.click()
        time.sleep(3)
        page.screenshot(path="screenshots/debug_after_cust_click.png")
        print("After cust click URL:", page.url)
        print("Dialog content after click:\n", dialog_content.inner_text()[:250].replace("\n", " "))
        
        # Now click site location if visible
        site_clickable = dialog_content.locator(".v-sheet.cursor-pointer, .v-card.cursor-pointer, tr.v-data-table__tr, .v-card, .v-list-item").first
        print("Clicking site item:", site_clickable.inner_text().strip().replace("\n", " ")[:60])
        site_clickable.click()
        time.sleep(3)
        print("Final URL:", page.url)
        page.screenshot(path="screenshots/debug_after_site_click.png")

        browser.close()

if __name__ == '__main__':
    run()

