import sys
from pathlib import Path
import time

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from playwright.sync_api import sync_playwright
from config.settings import settings, AUTH_STATE_PATH

def dump_form_elements():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(storage_state=str(AUTH_STATE_PATH))
        page = context.new_page()

        page.goto(f"{settings.BASE_URL}/admin/quotation/create", wait_until="domcontentloaded")
        time.sleep(3)

        # Find all elements containing 'Select a Customer' or 'Entity'
        html_snippets = page.evaluate('''() => {
            const results = [];
            const walk = (node) => {
                if (node.nodeType === Node.ELEMENT_NODE) {
                    const text = node.textContent || '';
                    if (text.includes('Select a Customer') || text.includes('Select an Entity') || text.includes('Quotation for')) {
                        results.push({
                            tag: node.tagName,
                            className: node.className,
                            id: node.id,
                            outerHTML: node.outerHTML.slice(0, 300)
                        });
                    }
                }
            };
            document.querySelectorAll('body *').forEach(walk);
            return results;
        }''')
        print(f"Matching elements found: {len(html_snippets)}")
        # Print the most specific (deepest) elements
        for el in html_snippets[-8:]:
            print(f"Tag: {el['tag']}, class: '{el['className']}', id: '{el['id']}'")
            print(f"HTML: {el['outerHTML']}\n---")

        browser.close()

if __name__ == "__main__":
    dump_form_elements()

