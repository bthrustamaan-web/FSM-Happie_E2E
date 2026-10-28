import time
from playwright.sync_api import sync_playwright

def inspect_grid():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            storage_state='infotech_auth_state.json',
            viewport={'width': 1600, 'height': 900}
        )
        page = context.new_page()
        page.goto('https://staging.infotech-accounting.com/sales/invoice/invoiceview', timeout=60000)
        page.wait_for_timeout(4000)
        
        # Click Awaiting Payment
        print("Clicking #btnSearchPayment...")
        page.click('#btnSearchPayment')
        page.wait_for_timeout(3000)
        
        rows = page.evaluate('''() => {
            let rowNodes = Array.from(document.querySelectorAll('.ag-center-cols-container .ag-row'));
            return rowNodes.map(r => {
                let cells = Array.from(r.querySelectorAll('.ag-cell')).map(c => c.innerText.trim());
                let badges = Array.from(r.querySelectorAll('.badge, span[class*="badge"], span[class*="tag"], [class*="cr"], [class*="op"]')).map(b => b.innerText.trim());
                return {
                    text: r.innerText.replace(/\\n+/g, ' | '),
                    cells: cells,
                    badges: badges
                };
            });
        }''')
        print(f"Found {len(rows)} rows in Awaiting Payment:")
        for r in rows[:10]:
            print("ROW:", r['text'])
            if r['badges']:
                print("  BADGES:", r['badges'])
                
        browser.close()

if __name__ == '__main__':
    inspect_grid()

