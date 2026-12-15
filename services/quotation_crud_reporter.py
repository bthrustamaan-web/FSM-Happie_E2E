"""
Quotation Full CRUD & Multi-Status Lifecycle Visual HTML Report Generator
========================================================================
Generates self-contained, interactive HTML reports with embedded screenshots,
multi-status transition diagrams, scenario execution matrices, and audit summaries.
"""

import json
import base64
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
from config.settings import REPORTS_DIR


class QuotationCRUDReporter:
    """Generates visual HTML test reports for Quotation CRUD & Multi-Status Scenarios."""

    @staticmethod
    def _image_to_base64(image_path: Path) -> Optional[str]:
        p = Path(image_path)
        if not p.exists():
            return None
        try:
            with open(p, "rb") as f:
                encoded = base64.b64encode(f.read()).decode("utf-8")
            return f"data:image/png;base64,{encoded}"
        except Exception:
            return None

    @classmethod
    def generate_report(
        cls,
        test_results: List[Dict[str, Any]],
        screenshots: Dict[str, Path],
        overall_status: str = "PASSED",
        rag_summary: Optional[Dict[str, Any]] = None
    ) -> Path:
        """
        Builds standalone HTML dashboard report for Quotation Full Lifecycle.
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        passed_count = sum(1 for t in test_results if t.get("passed", False))
        failed_count = len(test_results) - passed_count
        pass_rate = (passed_count / len(test_results) * 100) if test_results else 100.0

        status_color = "#10b981" if pass_rate == 100.0 else "#ef4444"
        status_bg = "#ecfdf5" if pass_rate == 100.0 else "#fef2f2"
        status_border = "#a7f3d0" if pass_rate == 100.0 else "#fecaca"

        # Screenshots HTML
        import html as _html
        screenshots_html = ""
        for label, img_path in screenshots.items():
            b64 = cls._image_to_base64(img_path)
            if b64:
                safe_label = _html.escape(str(label), quote=True)
                screenshots_html += f"""
                <div class="screenshot-card">
                    <h4>{safe_label}</h4>
                    <div class="img-wrapper" data-title="{safe_label}" onclick="openImgModal(this)" title="Click to preview enlarged image">
                        <img src="{b64}" alt="{safe_label}" loading="lazy"/>
                        <div class="img-overlay"><span>🔍 Click to Enlarge</span></div>
                    </div>
                </div>
                """

        # Table rows HTML
        table_rows_html = ""
        for item in test_results:
            badge_class = "badge-pass" if item.get("passed") else "badge-fail"
            badge_text = "PASS" if item.get("passed") else "FAIL"
            table_rows_html += f"""
            <tr>
                <td><strong>{item.get('code', 'TC')}</strong></td>
                <td><span class="category-tag">{item.get('category', 'CRUD')}</span></td>
                <td>{item.get('title', '')}</td>
                <td><span class="{badge_class}">{badge_text}</span></td>
                <td>{item.get('details', '')}</td>
            </tr>
            """

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Quotation Full CRUD & Multi-Status Lifecycle Test Report</title>
    <style>
        :root {{
            --bg-main: #f8fafc;
            --card-bg: #ffffff;
            --border-color: #e2e8f0;
            --primary: #0284c7;
            --text-dark: #0f172a;
            --text-muted: #64748b;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background: var(--bg-main);
            color: var(--text-dark);
            margin: 0;
            padding: 24px;
        }}
        .container {{
            max-width: 1280px;
            margin: 0 auto;
        }}
        .header-card {{
            background: var(--card-bg);
            border-radius: 12px;
            padding: 24px 32px;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
            margin-bottom: 24px;
            border-top: 5px solid {status_color};
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .header-left h1 {{
            margin: 0 0 6px 0;
            font-size: 24px;
            color: var(--text-dark);
        }}
        .header-left p {{
            margin: 0;
            color: var(--text-muted);
            font-size: 14px;
        }}
        .status-pill {{
            background: {status_bg};
            color: {status_color};
            border: 1px solid {status_border};
            padding: 8px 18px;
            border-radius: 9999px;
            font-weight: 700;
            font-size: 15px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }}
        .metric-card {{
            background: var(--card-bg);
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
            border: 1px solid var(--border-color);
        }}
        .metric-card .title {{
            font-size: 13px;
            color: var(--text-muted);
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-bottom: 8px;
        }}
        .metric-card .value {{
            font-size: 28px;
            font-weight: 700;
            color: var(--text-dark);
        }}
        .lifecycle-card {{
            background: #ffffff;
            border-radius: 12px;
            padding: 20px 24px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
            border: 1px solid var(--border-color);
            margin-bottom: 24px;
        }}
        .lifecycle-card h3 {{
            margin: 0 0 14px 0;
            font-size: 16px;
            color: var(--text-dark);
        }}
        .pipeline {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 12px;
        }}
        .stage {{
            background: #f1f5f9;
            padding: 10px 18px;
            border-radius: 8px;
            font-weight: 700;
            font-size: 13px;
            border: 1px solid #cbd5e1;
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        .stage.draft {{ background: #e0f2fe; color: #0369a1; border-color: #7dd3fc; }}
        .stage.sent {{ background: #fef3c7; color: #b45309; border-color: #fde68a; }}
        .stage.accepted {{ background: #dcfce7; color: #15803d; border-color: #86efac; }}
        .stage.rejected {{ background: #fee2e2; color: #b91c1c; border-color: #fca5a5; }}
        .arrow {{ color: #94a3b8; font-size: 20px; font-weight: bold; }}
        .section-card {{
            background: var(--card-bg);
            border-radius: 12px;
            padding: 24px;
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.05);
            border: 1px solid var(--border-color);
            margin-bottom: 24px;
        }}
        .section-card h2 {{
            margin: 0 0 16px 0;
            font-size: 18px;
            color: var(--text-dark);
            border-bottom: 1px solid var(--border-color);
            padding-bottom: 12px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 14px;
        }}
        th {{
            background: #f1f5f9;
            text-align: left;
            padding: 12px 16px;
            font-weight: 600;
            color: #334155;
            border-bottom: 2px solid var(--border-color);
        }}
        td {{
            padding: 14px 16px;
            border-bottom: 1px solid var(--border-color);
            vertical-align: top;
        }}
        tr:hover td {{
            background: #f8fafc;
        }}
        .badge-pass {{
            background: #dcfce7;
            color: #15803d;
            padding: 4px 10px;
            border-radius: 6px;
            font-weight: 600;
            font-size: 12px;
            display: inline-block;
        }}
        .badge-fail {{
            background: #fee2e2;
            color: #b91c1c;
            padding: 4px 10px;
            border-radius: 6px;
            font-weight: 600;
            font-size: 12px;
            display: inline-block;
        }}
        .category-tag {{
            background: #e0f2fe;
            color: #0369a1;
            padding: 3px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: 600;
        }}
        .gallery-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(360px, 1fr));
            gap: 16px;
        }}
        .screenshot-card {{
            border: 1px solid var(--border-color);
            border-radius: 8px;
            overflow: hidden;
            background: #fafafa;
        }}
        .screenshot-card h4 {{
            margin: 0;
            padding: 10px 14px;
            background: #f1f5f9;
            font-size: 13px;
            border-bottom: 1px solid var(--border-color);
            color: #334155;
        }}
        .screenshot-card .img-wrapper {{
            padding: 8px;
            text-align: center;
            position: relative;
            cursor: pointer;
            overflow: hidden;
        }}
        .screenshot-card .img-overlay {{
            position: absolute;
            inset: 8px;
            background: rgba(15, 23, 42, 0.55);
            display: flex;
            align-items: center;
            justify-content: center;
            color: #ffffff;
            font-size: 13px;
            font-weight: 600;
            border-radius: 4px;
            opacity: 0;
            transition: opacity 0.2s ease;
            pointer-events: none;
        }}
        .screenshot-card .img-wrapper:hover .img-overlay {{
            opacity: 1;
        }}
        .screenshot-card img {{
            max-width: 100%;
            height: auto;
            border-radius: 4px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            transition: transform 0.2s;
            display: block;
            margin: 0 auto;
        }}
        .screenshot-card img:hover {{
            transform: scale(1.02);
        }}
        .img-modal {{
            display: none;
            position: fixed;
            z-index: 999999;
            inset: 0;
            background: rgba(11, 17, 32, 0.94);
            backdrop-filter: blur(6px);
            align-items: center;
            justify-content: center;
            flex-direction: column;
            padding: 20px;
        }}
        .img-modal-content {{
            max-width: 95%;
            max-height: 86vh;
            border-radius: 8px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.9);
            border: 1px solid #475569;
            object-fit: contain;
        }}
        .img-modal-title {{
            color: #f8fafc;
            font-size: 15px;
            font-weight: 600;
            margin-bottom: 12px;
        }}
        .img-modal-close {{
            position: absolute;
            top: 16px;
            right: 28px;
            color: #f8fafc;
            font-size: 36px;
            font-weight: bold;
            cursor: pointer;
            line-height: 1;
        }}
        .img-modal-close:hover {{ color: #38bdf8; }}
        .footer {{
            text-align: center;
            font-size: 13px;
            color: var(--text-muted);
            margin-top: 32px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header-card">
            <div class="header-left">
                <h1>Quotation Full CRUD & Multi-Status Lifecycle Report</h1>
                <p>Genic Teams CRM Automation • Generated: {timestamp}</p>
            </div>
            <div>
                <span class="status-pill">{overall_status} ({pass_rate:.1f}%)</span>
            </div>
        </div>

        <!-- Multi-Status Lifecycle Pipeline -->
        <div class="lifecycle-card">
            <h3>Verified Multi-Status Lifecycle State Machine</h3>
            <div class="pipeline">
                <div class="stage draft">1. CREATE (DRAFT)</div>
                <div class="arrow">➔</div>
                <div class="stage sent">2. MARK AS SEND (SENT)</div>
                <div class="arrow">➔</div>
                <div class="stage accepted">3. MARK AS ACCEPTED (ACCEPTED)</div>
                <div class="arrow">|</div>
                <div class="stage rejected">ALT: MARK AS REJECTED (REJECTED)</div>
            </div>
        </div>

        <!-- Metrics -->
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="title">Total Scenarios</div>
                <div class="value">{len(test_results)}</div>
            </div>
            <div class="metric-card">
                <div class="title">Passed</div>
                <div class="value" style="color: #10b981;">{passed_count}</div>
            </div>
            <div class="metric-card">
                <div class="title">Failed</div>
                <div class="value" style="color: {'#ef4444' if failed_count > 0 else '#64748b'};">{failed_count}</div>
            </div>
            <div class="metric-card">
                <div class="title">Accuracy Rate</div>
                <div class="value" style="color: {status_color};">{pass_rate:.1f}%</div>
            </div>
        </div>

        <!-- Scenarios Table -->
        <div class="section-card">
            <h2>Detailed Scenario Execution Matrix</h2>
            <table>
                <thead>
                    <tr>
                        <th style="width: 70px;">Code</th>
                        <th style="width: 170px;">Category</th>
                        <th style="width: 280px;">Scenario Title</th>
                        <th style="width: 80px;">Result</th>
                        <th>Verification & Audit Evidence</th>
                    </tr>
                </thead>
                <tbody>
                    {table_rows_html}
                </tbody>
            </table>
        </div>

        <!-- Screenshots -->
        <div class="section-card">
            <h2>Visual Evidence & Status Transition Screenshots</h2>
            <div class="gallery-grid">
                {screenshots_html}
            </div>
        </div>

        <!-- Footer -->
        <div class="footer">
            <p>Antigravity Autonomous Test Suite • Genic Teams Quotation Automation Framework</p>
        </div>
    </div>
    <div id="imgModal" class="img-modal" onclick="if (event.target === this) closeImgModal()">
        <span class="img-modal-close" onclick="closeImgModal()">&times;</span>
        <div class="img-modal-title" id="imgModalTitle"></div>
        <img class="img-modal-content" id="imgModalImg" alt="Enlarged screenshot" />
    </div>
    <script>
        function openImgModal(el) {{
            const img = el.querySelector('img');
            if (!img) return;
            document.getElementById('imgModalImg').src = img.src;
            document.getElementById('imgModalTitle').textContent = el.dataset.title || img.alt || 'Screenshot Preview';
            document.getElementById('imgModal').style.display = 'flex';
        }}
        function closeImgModal() {{
            document.getElementById('imgModal').style.display = 'none';
            document.getElementById('imgModalImg').src = '';
        }}
        document.addEventListener('keydown', function(e) {{
            if (e.key === 'Escape') closeImgModal();
        }});
    </script>
</body>
</html>
"""
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        report_file = REPORTS_DIR / "quotation_crud_report.html"
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(html_content)

        print(f"[QuotationCRUDReporter] Generated visual report at: {report_file}")
        return report_file

