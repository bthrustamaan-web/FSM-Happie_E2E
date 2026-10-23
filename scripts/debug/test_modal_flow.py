import time
from playwright.sync_api import sync_playwright

def test_flow():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state='auth_state.json')
        page = ctx.new_page()
        page.goto("https://stg-happie.businessthrust.com/admin/project?status=all")
        page.wait_for_selector(".v-data-table__tr, tbody tr", timeout=20000)
        time.sleep(2)
        
        btn = page.locator("button.custom-btn-color:has-text('CREATE'), button:has-text('CREATE')").first
        btn.click()
        time.sleep(2)
        
        dialog = page.locator(".v-dialog--active, .customer-dialog").first
        print("Customer dialog visible:", dialog.is_visible())
        
        # Click first customer item or table row
        cust_row = dialog.locator("tr.v-data-table__tr, tbody tr, .v-card, .v-list-item").first
        print("Cust row text:", cust_row.inner_text().replace('\n', ' ')[:100])
        cust_row.click()
        time.sleep(3)
        
        # Now check site dialog
        site_dialog = page.locator(".v-dialog--active, .v-dialog").first
        print("Site dialog visible:", site_dialog.is_visible())
        print("Site dialog text:", site_dialog.inner_text().replace('\n', ' ')[:150])
        
        site_row = site_dialog.locator("tr.v-data-table__tr, tbody tr, .v-card, .v-list-item").first
        print("Site row text:", site_row.inner_text().replace('\n', ' ')[:100])
        site_row.click()
        time.sleep(3)
        
        print("Landed URL:", page.url)
        browser.close()

if __name__ == "__main__":
    test_flow()

