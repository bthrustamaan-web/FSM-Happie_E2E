import time
from playwright.sync_api import sync_playwright

def test():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(storage_state='auth_state.json')
        page = ctx.new_page()
        
        # Create a fresh project to test update
        page.goto('https://stg-happie.businessthrust.com/admin/project/create?customer=89&property=142')
        page.wait_for_selector("input", timeout=20000)
        time.sleep(2)
        
        name_input = page.locator(".v-input:has-text('Project Name') input").first
        name_input.click()
        name_input.fill("TEST_ORIG_NAME_123")
        
        save_btn = page.locator("button.cyan:has-text('SAVE'), button:has-text('SAVE')").locator("visible=true").first
        save_btn.click()
        page.wait_for_url(lambda u: "/detail/" in u, timeout=20000)
        print("Created project at:", page.url)
        detail_url = page.url
        
        # Click EDIT
        edit_btn = page.locator("button:has-text('EDIT')").first
        edit_btn.click()
        page.wait_for_url(lambda u: "/update/" in u, timeout=20000)
        time.sleep(2)
        
        # Test filling new name
        update_name_input = page.locator(".v-input:has-text('Project Name') input").first
        print("Before update, input value:", update_name_input.input_value())
        update_name_input.click()
        update_name_input.fill("TEST_UPDATED_NAME_999")
        print("After fill, input value:", update_name_input.input_value())
        
        # Update description
        desc_area = page.locator(".v-input:has-text('Description') textarea, textarea").first
        desc_area.click()
        desc_area.fill("Updated Scope Description Successfully!")
        
        # Click save
        update_btn = page.locator("button.cyan:has-text('SAVE'), button:has-text('UPDATE'), button:has-text('SAVE')").locator("visible=true").first
        print("Update btn disabled:", update_btn.get_attribute("disabled"))
        update_btn.click()
        
        page.wait_for_url(lambda u: "/detail/" in u, timeout=20000)
        time.sleep(2)
        
        body_text = page.locator("body").inner_text()
        print("Contains 'TEST_UPDATED_NAME_999':", "TEST_UPDATED_NAME_999" in body_text)
        print("Contains 'Updated Scope Description Successfully!':", "Updated Scope Description Successfully!" in body_text)
        
        browser.close()

if __name__ == '__main__':
    test()

