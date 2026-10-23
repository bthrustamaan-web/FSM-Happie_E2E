from playwright.sync_api import sync_playwright

def test_edit_fields():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(storage_state='auth_state.json')
        page = context.new_page()
        page.goto('https://stg-happie.businessthrust.com/admin/project/detail/6140')
        page.wait_for_timeout(2000)
        
        # Check if project 6140 is finished (remember TC08 marked it as finished!)
        chips = [c.inner_text().strip() for c in page.locator(".v-chip").all()]
        print("6140 CHIPS:", chips)
        
        # Go to create a fresh project or test update on a not-started one
        # Let's create a quick test project
        page.goto('https://stg-happie.businessthrust.com/admin/project/create?customer=89&property=142')
        page.wait_for_timeout(2000)
        
        # Let's test filling with locator.fill(force=True) vs keyboard
        name_inp = page.locator(".v-text-field:has-text('Project Name') input").first
        name_inp.click(force=True)
        name_inp.fill("ORIGINAL_NAME_BEFORE_EDIT")
        print("FILLED ORIGINAL:", name_inp.input_value())
        
        save_btn = page.locator("button.cyan:has-text('SAVE'), button:has-text('SAVE')").locator("visible=true").first
        save_btn.click()
        page.wait_for_url(lambda u: "/detail/" in u, timeout=20000)
        print("DETAIL URL:", page.url)
        detail_url = page.url
        
        # Now click EDIT
        edit_btn = page.locator("button:has-text('EDIT')").first
        edit_btn.click()
        page.wait_for_url(lambda u: "/update/" in u, timeout=20000)
        page.wait_for_timeout(2000)
        
        # Now let's test how to properly edit Project Name
        edit_name_inp = page.locator(".v-text-field:has-text('Project Name') input").first
        print("CURRENT VALUE ON EDIT:", edit_name_inp.input_value())
        edit_name_inp.click(force=True)
        edit_name_inp.fill("UPDATED_NEW_NAME_VERIFIED")
        print("AFTER FILL:", edit_name_inp.input_value())
        
        # Also edit reference
        ref_inp = page.locator(".v-text-field:has-text('Reference') input").first
        if ref_inp.count() > 0:
            ref_inp.click(force=True)
            ref_inp.fill("UPD-REF-777")
            print("AFTER REF FILL:", ref_inp.input_value())
            
        # Click UPDATE
        update_btn = page.locator("button:has-text('UPDATE'), button.cyan:has-text('SAVE')").locator("visible=true").first
        print("UPDATE BTN DISABLED:", update_btn.get_attribute("disabled"))
        update_btn.click()
        page.wait_for_url(lambda u: "/detail/" in u, timeout=20000)
        page.wait_for_timeout(2000)
        
        print("SAVED! Detail text contains 'UPDATED_NEW_NAME_VERIFIED':", "UPDATED_NEW_NAME_VERIFIED" in page.locator("body").inner_text())
        print("SAVED! Detail text contains 'UPD-REF-777':", "UPD-REF-777" in page.locator("body").inner_text())
        
        browser.close()

if __name__ == "__main__":
    test_edit_fields()
