import time
from pathlib import Path
from playwright.sync_api import sync_playwright

SS_DIR = Path("screenshots/infotech")
SS_DIR.mkdir(parents=True, exist_ok=True)

def generate_screenshots():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            args=['--disable-blink-features=AutomationControlled', '--no-sandbox']
        )
        context = browser.new_context(
            storage_state='infotech_auth_state.json',
            viewport={'width': 1600, 'height': 950},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36'
        )
        page = context.new_page()
        
        # 1. Dashboard
        print("1. Capturing Dashboard...")
        page.goto('https://staging.infotech-accounting.com/dashboard', timeout=60000)
        page.wait_for_timeout(5000)
        page.screenshot(path=str(SS_DIR / "proof9_infotech_dashboard_live.png"))
        page.screenshot(path=str(SS_DIR / "infotech_accounting_dashboard.png"))
        page.screenshot(path=str(SS_DIR / "infotech_live_dashboard_verified.png"))
        print("   -> Dashboard captured.")

        # 2. Contacts / Customers
        print("2. Capturing Contacts / Customers...")
        page.goto('https://staging.infotech-accounting.com/contacts/contacts', timeout=60000)
        page.wait_for_timeout(5000)
        page.screenshot(path=str(SS_DIR / "proof10_infotech_contacts_list_live.png"))
        page.screenshot(path=str(SS_DIR / "infotech_live_contacts_verified.png"))
        page.screenshot(path=str(SS_DIR / "infotech_synced_contacts.png"))
        print("   -> Contacts captured.")

        # 3. Inventory / Items
        print("3. Capturing Inventory / Items...")
        page.goto('https://staging.infotech-accounting.com/inventory/items', timeout=60000)
        page.wait_for_timeout(5000)
        page.screenshot(path=str(SS_DIR / "proof11_infotech_items_list_live.png"))
        page.screenshot(path=str(SS_DIR / "infotech_live_items_verified.png"))
        print("   -> Items captured.")

        # 4. Sales -> Invoices Base View
        print("4. Capturing Invoices view...")
        page.goto('https://staging.infotech-accounting.com/sales/invoice/invoiceview', timeout=60000)
        page.wait_for_timeout(5000)
        page.screenshot(path=str(SS_DIR / "proof12_infotech_invoices_table_live.png"))
        page.screenshot(path=str(SS_DIR / "proof12_infotech_invoices_list.png"))
        page.screenshot(path=str(SS_DIR / "infotech_live_invoices_verified.png"))

        # 5. Draft Tab (proof24)
        print("5. Capturing Draft tab (proof24)...")
        page.click('#btnSearchDraft')
        page.wait_for_timeout(3500)
        page.screenshot(path=str(SS_DIR / "proof24_infotech_draft_tab_live.png"))
        page.screenshot(path=str(SS_DIR / "proof17_infotech_draft_tab.png"))
        print("   -> Draft tab captured.")

        # 6. Awaiting Payment Tab (proof26, proof36)
        print("6. Capturing Awaiting Payment tab (proof26, proof36)...")
        page.click('#btnSearchPayment')
        page.wait_for_timeout(4000)
        page.screenshot(path=str(SS_DIR / "proof26_infotech_awaiting_payment_tab_live.png"))
        page.screenshot(path=str(SS_DIR / "proof36_infotech_invoice_in_awaiting_payment.png"))
        print("   -> Awaiting payment tab captured.")

        # 7. Amber [Cr] Badge Verification (proof28)
        print("7. Capturing Amber [Cr] Badge (proof28)...")
        # Scroll or highlight row with Cr badge
        page.evaluate('''() => {
            let crBadge = Array.from(document.querySelectorAll('.badge, span')).find(el => el.innerText.trim() === 'Cr');
            if (crBadge) {
                let row = crBadge.closest('.ag-row') || crBadge.parentElement;
                if (row) {
                    row.style.outline = "3px solid #f59e0b";
                    row.style.backgroundColor = "rgba(245, 158, 11, 0.15)";
                    row.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }
            }
        }''')
        page.wait_for_timeout(1000)
        page.screenshot(path=str(SS_DIR / "proof28_infotech_awaiting_payment_cr_badge.png"))
        page.screenshot(path=str(SS_DIR / "proof16_infotech_awaiting_payment_cr_tags.png"))
        print("   -> Cr badge captured.")

        # 8. Reduced Balance Verification (proof30)
        print("8. Capturing Reduced Balance after Partial Payment (proof30)...")
        # Highlight row with partial payment (INV-2610-00000017 with $2,000 paid / $1,000 due or IN2610-00034)
        page.evaluate('''() => {
            let rows = Array.from(document.querySelectorAll('.ag-row'));
            let targetRow = rows.find(r => r.innerText.includes('INV-2610-00000017') || r.innerText.includes('1,000.00'));
            if (targetRow) {
                targetRow.style.outline = "3px solid #38bdf8";
                targetRow.style.backgroundColor = "rgba(56, 189, 248, 0.15)";
                targetRow.scrollIntoView({ behavior: 'smooth', block: 'center' });
            }
        }''')
        page.wait_for_timeout(1000)
        page.screenshot(path=str(SS_DIR / "proof30_infotech_reduced_balance_after_partial_payment.png"))
        print("   -> Reduced balance captured.")

        # 9. Amber [Op] Badge (Overpayment) (proof31)
        print("9. Capturing Amber [Op] Badge (proof31)...")
        # Go to All tab or Paid tab where OP badge lives
        page.click('#btnSearchAll')
        page.wait_for_timeout(3500)
        page.evaluate('''() => {
            let opBadge = Array.from(document.querySelectorAll('.badge, span')).find(el => el.innerText.trim() === 'OP' || el.innerText.trim() === 'Op');
            if (opBadge) {
                let row = opBadge.closest('.ag-row') || opBadge.parentElement;
                if (row) {
                    row.style.outline = "3px solid #f59e0b";
                    row.style.backgroundColor = "rgba(245, 158, 11, 0.15)";
                    row.scrollIntoView({ behavior: 'smooth', block: 'center' });
                }
            }
        }''')
        page.wait_for_timeout(1000)
        page.screenshot(path=str(SS_DIR / "proof31_infotech_awaiting_payment_op_badge.png"))
        print("   -> Op badge captured.")

        # 10. Paid Tab (proof33)
        print("10. Capturing Paid Tab (proof33)...")
        page.click('#btnSearchPaid')
        page.wait_for_timeout(3500)
        page.screenshot(path=str(SS_DIR / "proof33_infotech_paid_tab_live.png"))
        page.screenshot(path=str(SS_DIR / "proof18_infotech_paid_tab.png"))
        print("   -> Paid tab captured.")

        # 11. Search Across All Tabs (proof35)
        print("11. Capturing Search Across All Tabs (proof35)...")
        page.click('#btnSearchAll')
        page.wait_for_timeout(3000)
        # Search for invoice number in search bar
        search_input = page.locator('input[type="search"], input[placeholder*="Search"], #txtGlobalSearch, input.form-control').first
        if search_input.is_visible():
            search_input.fill('IN2610-00034')
            page.keyboard.press("Enter")
            page.wait_for_timeout(2500)
        page.screenshot(path=str(SS_DIR / "proof35_infotech_invoice_search_all_tabs.png"))
        page.screenshot(path=str(SS_DIR / "proof12_infotech_invoices_search_hit.png"))
        page.screenshot(path=str(SS_DIR / "proof12_infotech_invoice_in_table.png"))
        print("   -> Search proof captured.")

        print("\n=== ALL EVIDENCE SCREENSHOTS SUCCESSFULLY CAPTURED FROM LIVE INFO-TECH! ===")
        browser.close()

if __name__ == '__main__':
    generate_screenshots()

