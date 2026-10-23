import time
from playwright.sync_api import sync_playwright

def test_modal_chain():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state='auth_state.json')
        page = ctx.new_page()
        page.goto("https://stg-happie.businessthrust.com/admin/project?status=all")
        page.wait_for_selector(".v-data-table__tr, tbody tr", timeout=20000)
        time.sleep(2)
        
        create_btn = page.locator("button.custom-btn-color:has-text('CREATE'), button:has-text('CREATE')").first
        create_btn.wait_for(state="visible", timeout=15000)
        create_btn.click()
        print("Clicked CREATE button.")
        
        # 1. Wait for customer chips to appear inside active dialog
        page.wait_for_selector(".v-dialog--active .v-chip, .v-dialog--active [class*='chip']", timeout=20000)
        time.sleep(1)
        
        # Select customer chip
        cust_chip = page.locator(".v-dialog--active .v-chip").first
        print("Clicking customer chip:", cust_chip.inner_text())
        cust_chip.click()
        
        # 2. Wait for site location step to appear
        page.wait_for_selector(".v-dialog--active:has-text('Site Location'), .v-dialog--active:has-text('Service')", timeout=20000)
        page.wait_for_selector(".v-dialog--active .v-chip, .v-dialog--active [class*='chip']", timeout=20000)
        time.sleep(1)
        
        site_chip = page.locator(".v-dialog--active .v-chip").first
        print("Clicking site chip:", site_chip.inner_text())
        site_chip.click()
        
        # 3. Wait for redirect
        page.wait_for_url(lambda u: "/project/create" in u and "customer=" in u, timeout=25000)
        print("LANDED SUCCESSFULLY ON:", page.url)
        page.screenshot(path="screenshots/verified_modal_landing.png")
        
        browser.close()

if __name__ == "__main__":
    test_modal_chain()

