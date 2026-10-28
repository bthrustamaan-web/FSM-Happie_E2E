from playwright.sync_api import sync_playwright

def find_op_badges():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            storage_state='infotech_auth_state.json',
            viewport={'width': 1600, 'height': 900}
        )
        page = context.new_page()
        page.goto('https://staging.infotech-accounting.com/sales/invoice/invoiceview', timeout=60000)
        page.wait_for_timeout(4000)
        
        for tab_id in ['#btnSearchAll', '#btnSearchPayment', '#btnSearchPaid']:
            print(f"Checking tab {tab_id}...")
            page.click(tab_id)
            page.wait_for_timeout(3000)
            
            rows = page.evaluate('''() => {
                let rowNodes = Array.from(document.querySelectorAll('.ag-center-cols-container .ag-row'));
                return rowNodes.map(r => ({
                    text: r.innerText.replace(/\\n+/g, ' | '),
                    html: r.innerHTML
                }));
            }''')
            for r in rows:
                if 'op' in r['text'].lower() or 'overpayment' in r['text'].lower() or 'badge' in r['html'].lower():
                    print("  MATCH:", r['text'])
                    
        browser.close()

if __name__ == '__main__':
    find_op_badges()

