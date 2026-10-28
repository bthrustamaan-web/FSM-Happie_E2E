from playwright.sync_api import sync_playwright

def inspect():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            storage_state='infotech_auth_state.json',
            viewport={'width': 1600, 'height': 900}
        )
        page = context.new_page()
        
        # Test 1: Invoices view
        page.goto('https://staging.infotech-accounting.com/sales/invoice/invoiceview', timeout=60000)
        page.wait_for_timeout(5000)
        print("Page URL:", page.url)
        print("Page Title:", page.title())
        
        # Check tabs text and selectors
        tabs_info = page.evaluate('''() => {
            let els = Array.from(document.querySelectorAll('.nav-tabs a, .nav-tabs button, .nav-link, [role="tab"]'));
            return els.map(e => ({
                text: e.innerText.trim(),
                href: e.getAttribute('href'),
                id: e.id,
                className: e.className
            }));
        }''')
        print("Tabs info:", tabs_info)
        
        # Check table / grid rows
        grid_info = page.evaluate('''() => {
            let rows = Array.from(document.querySelectorAll('.ag-row, table tbody tr'));
            return {
                rowCount: rows.length,
                samples: rows.slice(0, 5).map(r => r.innerText.replace(/\\n+/g, ' | '))
            };
        }''')
        print("Grid info:", grid_info)
        
        browser.close()

if __name__ == '__main__':
    inspect()

