import time
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from playwright.sync_api import sync_playwright
from config.settings import settings

def test_login():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context()
        page = ctx.new_page()
        page.goto(settings.LOGIN_URL)
        time.sleep(2)
        
        page.locator("input[type='text'], input[type='email']").first.fill(settings.ADMIN_EMAIL)
        page.locator("input[type='password']").first.fill(settings.ADMIN_PASSWORD)
        
        sign_in = page.locator("button:has-text('Sign In'), button:has-text('SIGN IN')").first
        sign_in.click()
        
        # Wait 10 seconds and see what the page does
        for i in range(10):
            time.sleep(1)
            print(f"Sec {i+1}: URL={page.url}")
            if "dashboard" in page.url or "login" not in page.url:
                print("Redirected!")
                break
                
        print("Final URL:", page.url)
        print("Page title:", page.title())
        print("Body text snippet:\n", page.locator("body").inner_text()[:400].replace("\n", " "))
        
        # If redirected, save auth state
        if "login" not in page.url:
            ctx.storage_state(path="auth_state.json")
            print("Successfully saved auth_state.json!")

        browser.close()

if __name__ == "__main__":
    test_login()
