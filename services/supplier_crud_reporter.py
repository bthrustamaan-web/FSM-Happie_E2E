"""
Supplier CRUD & Relational Dependency Visual HTML Report Generator
==================================================================
Generates self-contained, interactive HTML reports with embedded screenshots,
scenario execution matrices, and RAG/LLM audit summaries for Supplier CRUD testing.
"""

import json
import base64
from pathlib import Path
from typing import Dict, Any, List, Optional
from datetime import datetime
from config.settings import REPORTS_DIR


class SupplierCRUDReporter:
    """Generates visual HTML test reports for Supplier CRUD & Relational Scenarios."""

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
        Builds standalone HTML dashboard report for Supplier CRUD & Relational Scenarios.
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        passed_count = sum(1 for t in test_results if t.get("passed", False))
        failed_count = len(test_results) - passed_count
        pass_rate = (passed_count / len(test_results) * 100) if test_results else 100.0

        status_color = "#10b981" if pass_rate == 100.0 else "#ef4444"
        status_bg = "#ecfdf5" if pass_rate == 100.0 else "#fef2f2"
        status_border = "#a7f3d0" if pass_rate == 100.0 else "#fecaca"

        # Screenshots HTML
        screenshots_html = ""
        for label, img_path in screenshots.items():
            b64 = cls._image_to_base64(img_path)
            if b64:
                screenshots_html += f"""
                <div class="screenshot-card">
                    <h4>{label}</h4>
                    <div class="img-wrapper" onclick="openModal('{b64}', '{label}')" title="🔍 Click to enlarge">
                        <img src="{b64}" alt="{label}" loading="lazy"/>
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
    <title>Supplier CRUD & Relational Test Report</title>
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
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }}
        .metric-card {{
            background: var(--card-bg);
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.03);
            border: 1px solid var(--border-color);
        }}
        .metric-label {{
            font-size: 13px;
            font-weight: 600;
            text-transform: uppercase;
            color: var(--text-muted);
            margin-bottom: 6px;
        }}
        .metric-value {{
            font-size: 28px;
            font-weight: 800;
            color: var(--text-dark);
        }}
        .section-card {{
            background: var(--card-bg);
            border-radius: 12px;
            padding: 24px 32px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.04);
            border: 1px solid var(--border-color);
            margin-bottom: 24px;
        }}
        .section-title {{
            font-size: 18px;
            font-weight: 700;
            margin-top: 0;
            margin-bottom: 18px;
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            font-size: 14px;
        }}
        th, td {{
            padding: 12px 16px;
            text-align: left;
            border-bottom: 1px solid var(--border-color);
        }}
        th {{
            background: #f1f5f9;
            color: #475569;
            font-weight: 600;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 0.5px;
        }}
        .badge-pass {{
            background: #dcfce7;
            color: #15803d;
            padding: 4px 10px;
            border-radius: 6px;
            font-weight: 700;
            font-size: 12px;
        }}
        .badge-fail {{
            background: #fee2e2;
            color: #b91c1c;
            padding: 4px 10px;
            border-radius: 6px;
            font-weight: 700;
            font-size: 12px;
        }}
        .category-tag {{
            background: #e0f2fe;
            color: #0369a1;
            padding: 3px 8px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 600;
        }}
        .gallery-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(360px, 1fr));
            gap: 20px;
        }}
        .screenshot-card {{
            border: 1px solid var(--border-color);
            border-radius: 8px;
            overflow: hidden;
            background: #f8fafc;
        }}
        .screenshot-card h4 {{
            margin: 0;
            padding: 10px 14px;
            background: #f1f5f9;
            font-size: 13px;
            color: #334155;
            border-bottom: 1px solid var(--border-color);
        }}
        .img-wrapper {{
            position: relative;
            cursor: pointer;
            overflow: hidden;
            display: block;
        }}
        .img-wrapper img {{
            width: 100%;
            height: 220px;
            object-fit: cover;
            object-position: top;
            display: block;
            transition: transform 0.2s;
        }}
        .img-overlay {{
            position: absolute;
            inset: 0;
            background: rgba(15, 23, 42, 0.65);
            display: flex;
            align-items: center;
            justify-content: center;
            color: #ffffff;
            font-size: 14px;
            font-weight: 600;
            opacity: 0;
            transition: opacity 0.2s ease;
        }}
        .img-wrapper:hover .img-overlay {{
            opacity: 1;
        }}
        .modal {{
            display: none;
            position: fixed;
            z-index: 999999;
            left: 0;
            top: 0;
            width: 100vw;
            height: 100vh;
            background-color: rgba(11, 17, 32, 0.94);
            backdrop-filter: blur(8px);
            align-items: center;
            justify-content: center;
            flex-direction: column;
            padding: 20px;
        }}
        .modal-content {{
            max-width: 95%;
            max-height: 88vh;
            border-radius: 8px;
            box-shadow: 0 10px 40px rgba(0, 0, 0, 0.9);
            border: 1px solid #475569;
            object-fit: contain;
        }}
        .modal-title {{
            color: #f8fafc;
            font-size: 16px;
            margin-bottom: 12px;
            font-weight: 600;
            letter-spacing: 0.5px;
        }}
        .modal-close {{
            position: absolute;
            top: 20px;
            right: 32px;
            color: #f8fafc;
            font-size: 36px;
            font-weight: bold;
            cursor: pointer;
            transition: color 0.2s;
        }}
        .modal-close:hover {{
            color: #38bdf8;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header-card">
            <div class="header-left">
                <h1>Supplier Full CRUD & Relational Test Report</h1>
                <p>Singapore Commercial Supplier Operations & Dependency Verification | Generated: {timestamp}</p>
            </div>
            <div class="status-pill">{overall_status} ({pass_rate:.1f}%)</div>
        </div>

        <div class="metrics-grid">
            <div class="metric-card">
                <div class="metric-label">Total Scenarios</div>
                <div class="metric-value">{len(test_results)}</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Passed Scenarios</div>
                <div class="metric-value" style="color: #10b981;">{passed_count}</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Failed Scenarios</div>
                <div class="metric-value" style="color: {'#ef4444' if failed_count > 0 else '#10b981'};">{failed_count}</div>
            </div>
            <div class="metric-card">
                <div class="metric-label">Success Rate</div>
                <div class="metric-value" style="color: {status_color};">{pass_rate:.1f}%</div>
            </div>
        </div>

        <div class="section-card">
            <h3 class="section-title">📋 Scenario Execution Matrix</h3>
            <table>
                <thead>
                    <tr>
                        <th style="width: 80px;">Code</th>
                        <th style="width: 170px;">Category</th>
                        <th>Test Scenario</th>
                        <th style="width: 90px;">Status</th>
                        <th>Verification Summary</th>
                    </tr>
                </thead>
                <tbody>
                    {table_rows_html}
                </tbody>
            </table>
        </div>

        <div class="section-card">
            <h3 class="section-title">📸 Visual Evidence Gallery</h3>
            <div class="gallery-grid">
                {screenshots_html if screenshots_html else "<p style='color: #64748b;'>No screenshots captured.</p>"}
            </div>
        </div>
    </div>

    <!-- Lightbox Modal -->
    <div id="imgModal" class="modal" onclick="closeModal()">
        <span class="modal-close" onclick="closeModal()">&times;</span>
        <div class="modal-title" id="modalTitle"></div>
        <img class="modal-content" id="modalImg" alt="Enlarged screenshot" />
    </div>

    <script>
        function openModal(src, title) {{
            const modal = document.getElementById('imgModal');
            const modalImg = document.getElementById('modalImg');
            const modalTitle = document.getElementById('modalTitle');
            modal.style.display = 'flex';
            modalImg.src = src;
            modalTitle.innerText = title;
        }}
        function closeModal() {{
            document.getElementById('imgModal').style.display = 'none';
        }}
        document.addEventListener('keydown', function(e) {{
            if (e.key === 'Escape') closeModal();
        }});
    </script>
</body>
</html>
"""
        report_file = REPORTS_DIR / "supplier_crud_report.html"
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(html_content)

        print(f"[SupplierCRUDReporter] Generated visual report at: {report_file}")
        return report_file

