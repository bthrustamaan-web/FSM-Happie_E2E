import time
from playwright.sync_api import sync_playwright

def authenticate_infotech():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox',
                '--disable-setuid-sandbox'
            ]
        )
        context = browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
            viewport={'width': 1280, 'height': 800}
        )
        page = context.new_page()
        page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
        
        print("Navigating to https://staging.infotech-accounting.com/dashboard ...")
        page.goto('https://staging.infotech-accounting.com/dashboard', timeout=60000)
        page.wait_for_timeout(3000)
        print("Page URL:", page.url, "Title:", page.title())
        
        if page.locator('#UserId').count() > 0:
            print("Entering credentials...")
            page.fill('#UserId', 'apiuser@genicteams.com')
            page.fill('#Password', 'Genicteams@123')
            page.click('#btnloginsubmit')
            
        print("Waiting for login or Turnstile resolution...")
        for i in range(25):
            time.sleep(1)
            # Check if any turnstile frame needs click
            for f in page.frames:
                if 'challenges.cloudflare.com' in f.url:
                    try:
                        box = f.locator('.ctp-checkbox-container, input[type="checkbox"], #challenge-stage').first
                        if box.is_visible():
                            print("Attempting to click Turnstile checkbox...")
                            box.click(timeout=2000)
                    except Exception:
                        pass
                        
            print(f"[{i+1}s] URL: {page.url} | Title: {page.title()}")
            if 'infotech-accounting.com' in page.url and 'login' not in page.url.lower():
                print(">>> LOGGED IN SUCCESSFULLY TO INFOTECH! <<<")
                page.wait_for_timeout(4000)
                context.storage_state(path='infotech_auth_state.json')
                print("Saved updated infotech_auth_state.json")
                page.screenshot(path='screenshots/infotech/infotech_accounting_dashboard.png')
                break
                
        browser.close()

if __name__ == '__main__':
    authenticate_infotech()

