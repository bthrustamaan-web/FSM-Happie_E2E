import time
from playwright.sync_api import sync_playwright

def test_chain():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state='auth_state.json')
        page = ctx.new_page()
        page.goto("https://stg-happie.businessthrust.com/admin/project?status=all")
        page.wait_for_selector(".v-data-table__tr, tbody tr", timeout=20000)
        time.sleep(2)
        
        # Click the exact CREATE button
        btn = page.locator("button.custom-btn-color:has-text('CREATE')").first
        btn.click()
        print("Clicked CREATE button.")
        
        # Wait for active dialog
        page.wait_for_selector(".v-dialog--active", timeout=15000)
        time.sleep(3)
        
        dialog = page.locator(".v-dialog--active").last
        
        # Find customer barcode span
        cust_target = dialog.locator("span.custom-barcode").first
        cust_target.wait_for(state="visible", timeout=15000)
        print("Clicking customer target:", cust_target.inner_text())
        cust_target.click()
        time.sleep(3)
        
        # Wait for site location step
        print("Dialog text after cust click:\n", dialog.inner_text()[:200].replace('\n', ' '))
        site_target = dialog.locator("span.custom-barcode, table.table-hover tr").first
        site_target.wait_for(state="visible", timeout=15000)
        print("Clicking site target:", site_target.inner_text())
        site_target.click()
        
        # Wait for redirect to project create
        page.wait_for_url(lambda u: "/project/create" in u and "customer=" in u, timeout=25000)
        print("LANDED SUCCESSFULLY ON:", page.url)
        page.screenshot(path="screenshots/modal_chain_success.png")
        
        browser.close()

if __name__ == "__main__":
    test_chain()
