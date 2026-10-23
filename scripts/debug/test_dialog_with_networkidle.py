import time
from playwright.sync_api import sync_playwright

def run():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state='auth_state.json')
        page = ctx.new_page()
        page.goto('https://stg-happie.businessthrust.com/admin/project?status=all')
        
        # Wait for network idle so all Vue components are attached
        page.wait_for_load_state("networkidle")
        time.sleep(2)
        
        btn = page.locator("button:has-text('CREATE')").first
        print("Button text:", btn.inner_text(), "visible:", btn.is_visible())
        btn.click()
        
        # Wait for dialog with timeout
        dialog = page.wait_for_selector(".customer-dialog, [role='dialog']", timeout=15000)
        print("Dialog found!")
        time.sleep(1)
        
        # Print all clickable elements inside dialog
        dialog_loc = page.locator(".customer-dialog, [role='dialog']").first
        print("Dialog text snippet:\n", dialog_loc.inner_text()[:300])
        
        # Look for customer cards inside dialog
        cards = dialog_loc.locator(".v-card, tr, .v-list-item").all()
        print("Cards count:", len(cards))
        for i, c in enumerate(cards[:5]):
            print(f"Card {i}: {c.inner_text().strip().replace(chr(10), ' ')[:80]}")
            
        browser.close()

if __name__ == '__main__':
    run()

