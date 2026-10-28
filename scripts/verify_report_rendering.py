import os
from pathlib import Path
from playwright.sync_api import sync_playwright

def verify():
    report_path = os.path.abspath('reports/infotech_master_report_latest.html')
    file_url = Path(report_path).as_uri()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={'width': 1600, 'height': 2400})
        page.goto(file_url)
        page.wait_for_timeout(2500)
        
        # Check image natural dimensions on evidence cards
        cards = page.evaluate('''() => {
            let cardNodes = Array.from(document.querySelectorAll('.evidence-card, [class*="card"]')).filter(el => el.querySelector('img'));
            return cardNodes.map(c => {
                let img = c.querySelector('img');
                let summary = c.querySelector('summary, strong, h4, h5')?.innerText?.trim();
                return {
                    summary: summary,
                    imgWidth: img ? img.naturalWidth : 0,
                    imgHeight: img ? img.naturalHeight : 0,
                    imgSrcLen: img ? img.src.length : 0
                };
            });
        }''')
        
        print(f"Verified {len(cards)} evidence image cards:")
        for c in cards:
            print(f"Card: {c['summary']} -> Dim: {c['imgWidth']}x{c['imgHeight']}, Data Len: {c['imgSrcLen']}")
            
        page.screenshot(path='verified_report_rendered.png', full_page=False)
        print("Screenshot of top section saved: verified_report_rendered.png")
        browser.close()

if __name__ == '__main__':
    verify()

