"""
Project Visual HTML Reporter Module
===================================
Generates a standalone, self-contained HTML verification report with embedded
base64 screenshots, lifecycle state flow diagrams, project costing metrics,
and audit trail verification for the Project CRUD test suite.
"""

import base64
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List


class ProjectCRUDReporter:
    """Generates visual dashboard HTML reports for Project automation suites."""

    def __init__(self, report_dir: Path):
        self.report_dir = Path(report_dir)
        self.report_dir.mkdir(parents=True, exist_ok=True)

    def _img_to_b64(self, img_path: Any) -> str:
        """Converts an image file to a base64 Data URL string."""
        if not img_path:
            return ""
        p = Path(img_path)
        if not p.exists() or not p.is_file():
            return ""
        try:
            with open(p, "rb") as f:
                data = base64.b64encode(f.read()).decode("utf-8")
            ext = p.suffix.lower().replace(".", "") or "png"
            return f"data:image/{ext};base64,{data}"
        except Exception:
            return ""

    def generate_report(self, suite_data: Dict[str, Any]) -> str:
        """Constructs and saves the self-contained HTML report."""
        report_file = self.report_dir / "project_crud_report.html"

        customer = suite_data.get("customer") or {}
        project = suite_data.get("project") or {}
        history = suite_data.get("history") or []
        scenarios: List[Dict[str, Any]] = suite_data.get("scenarios") or []
        screenshots: Dict[str, Any] = suite_data.get("screenshots") or {}

        total_scenarios = len(scenarios)
        passed_scenarios = sum(1 for s in scenarios if s.get("passed", False))
        failed_scenarios = total_scenarios - passed_scenarios
        pass_rate = (passed_scenarios / total_scenarios * 100) if total_scenarios > 0 else 0
        execution_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Convert screenshots to base64
        b64_screens = {}
        for k, v in screenshots.items():
            b64_screens[k] = self._img_to_b64(v)

        # Status flowchart Mermaid definition
        mermaid_chart = """graph LR
    A[+ CREATE / Modal] --> B[Not Started]
    B --> C[EDIT / Update]
    C --> B
    B -->|MARK AS IN-PROGRESS| D[In Progress]
    D -->|MARK AS HOLD| E[On Hold]
    E -->|MARK AS FINISHED| F[Finished]
    style A fill:#4a5568,stroke:#2d3748,color:#fff
    style B fill:#3182ce,stroke:#2b6cb0,color:#fff
    style C fill:#805ad5,stroke:#6b46c1,color:#fff
    style D fill:#dd6b20,stroke:#c05621,color:#fff
    style E fill:#d69e2e,stroke:#b7791f,color:#fff
    style F fill:#38a169,stroke:#2f855a,color:#fff"""

        # Build Scenario Rows HTML
        scenario_rows = ""
        for s in scenarios:
            name = s.get("name", "Unnamed Scenario")
            desc = s.get("description", "")
            passed = s.get("passed", False)
            details = s.get("details", "")
            duration = s.get("duration", "0.00s")
            badge_class = "badge-pass" if passed else "badge-fail"
            badge_text = "PASSED" if passed else "FAILED"

            scenario_rows += f"""
            <tr>
                <td><strong>{name}</strong><br><small style="color: #718096;">{desc}</small></td>
                <td><span class="badge {badge_class}">{badge_text}</span></td>
                <td><code>{details}</code></td>
                <td>{duration}</td>
            </tr>
            """

        # Build History Rows HTML
        history_rows = ""
        if history:
            for h in history:
                raw = h.get("raw", "")
                history_rows += f"<tr><td colspan='4'><code>{raw}</code></td></tr>"
        else:
            history_rows = "<tr><td colspan='4' style='text-align: center; color: #a0aec0;'>No history entries recorded.</td></tr>"

        # Build Gallery HTML
        gallery_items = ""
        for name, b64 in b64_screens.items():
            if not b64:
                continue
            title = name.replace("_", " ").title()
            gallery_items += f"""
            <div class="gallery-card" onclick="openModal('{b64}', '{title}')">
                <img src="{b64}" alt="{title}" loading="lazy"/>
                <div class="gallery-caption">{title}</div>
            </div>
            """

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Project CRUD Lifecycle & Relational Verification Report</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
    <script>mermaid.initialize({{startOnLoad:true, theme: 'neutral'}});</script>
    <style>
        :root {{
            --bg-primary: #f8fafc;
            --bg-card: #ffffff;
            --border-color: #e2e8f0;
            --text-primary: #1a202c;
            --text-secondary: #4a5568;
            --accent-blue: #3182ce;
            --accent-green: #38a169;
            --accent-red: #e53e3e;
            --accent-amber: #dd6b20;
            --accent-purple: #805ad5;
        }}
        * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
        body {{ background-color: var(--bg-primary); color: var(--text-primary); line-height: 1.5; padding: 30px; }}
        .container {{ max-width: 1400px; margin: 0 auto; }}
        
        /* Header Hero */
        .hero {{
            background: linear-gradient(135deg, #1a365d 0%, #2b6cb0 100%);
            color: white;
            padding: 35px 40px;
            border-radius: 16px;
            box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1);
            margin-bottom: 30px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .hero h1 {{ font-size: 26px; font-weight: 700; margin-bottom: 8px; }}
        .hero p {{ font-size: 14px; opacity: 0.9; }}
        .hero-meta {{ text-align: right; font-size: 13px; }}
        
        /* Metric Cards */
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }}
        .card {{
            background: var(--bg-card);
            padding: 22px;
            border-radius: 12px;
            border: 1px solid var(--border-color);
            box-shadow: 0 2px 4px rgba(0, 0, 0, 0.04);
        }}
        .card-title {{ font-size: 12px; text-transform: uppercase; letter-spacing: 0.05em; color: var(--text-secondary); margin-bottom: 8px; }}
        .card-value {{ font-size: 28px; font-weight: 700; color: var(--text-primary); }}
        
        /* Sections */
        .section {{ margin-bottom: 35px; }}
        .section-header {{ font-size: 18px; font-weight: 700; margin-bottom: 15px; display: flex; align-items: center; gap: 10px; }}
        
        /* Two Column Layout */
        .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
        @media(max-width: 900px) {{ .two-col {{ grid-template-columns: 1fr; }} }}

        /* Costing Table */
        .info-table {{ width: 100%; border-collapse: collapse; }}
        .info-table td {{ padding: 10px 14px; border-bottom: 1px solid var(--border-color); font-size: 14px; }}
        .info-table td:first-child {{ font-weight: 600; color: var(--text-secondary); width: 35%; }}
        
        /* Execution Matrix Table */
        .matrix-table {{ width: 100%; border-collapse: collapse; background: white; border-radius: 12px; overflow: hidden; border: 1px solid var(--border-color); }}
        .matrix-table th {{ background: #edf2f7; text-align: left; padding: 12px 16px; font-size: 13px; text-transform: uppercase; color: var(--text-secondary); }}
        .matrix-table td {{ padding: 14px 16px; border-top: 1px solid var(--border-color); font-size: 14px; vertical-align: middle; }}
        
        /* Badges */
        .badge {{ display: inline-block; padding: 4px 10px; border-radius: 9999px; font-size: 11px; font-weight: 700; text-transform: uppercase; }}
        .badge-pass {{ background: #c6f6d5; color: #22543d; }}
        .badge-fail {{ background: #fed7d7; color: #742a2a; }}
        .badge-status {{ background: #bee3f8; color: #2c5282; }}
        
        /* Screenshots Gallery */
        .gallery-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 20px; }}
        .gallery-card {{ background: white; border: 1px solid var(--border-color); border-radius: 10px; overflow: hidden; cursor: pointer; transition: transform 0.2s, box-shadow 0.2s; }}
        .gallery-card:hover {{ transform: translateY(-3px); box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1); }}
        .gallery-card img {{ width: 100%; height: 160px; object-fit: cover; border-bottom: 1px solid var(--border-color); }}
        .gallery-caption {{ padding: 10px 14px; font-size: 13px; font-weight: 600; color: var(--text-primary); text-align: center; }}
        
        /* Lightbox Modal */
        .modal {{ display: none; position: fixed; z-index: 9999; left: 0; top: 0; width: 100%; height: 100%; background-color: rgba(0,0,0,0.85); justify-content: center; align-items: center; }}
        .modal-content {{ max-width: 90%; max-height: 90%; border-radius: 8px; box-shadow: 0 10px 30px rgba(0,0,0,0.5); }}
        .modal-caption {{ color: white; text-align: center; margin-top: 15px; font-size: 16px; font-weight: 600; }}
        .close {{ position: absolute; top: 20px; right: 35px; color: white; font-size: 35px; font-weight: bold; cursor: pointer; }}
    </style>
</head>
<body>
    <div class="container">
        <!-- Hero Header -->
        <div class="hero">
            <div>
                <h1>Project CRUD Lifecycle & Status Machine Report</h1>
                <p>Enterprise Automation Suite &bull; Comprehensive End-to-End Validation &bull; Singapore Staging Environment</p>
            </div>
            <div class="hero-meta">
                <div>Executed At: <strong>{execution_time}</strong></div>
                <div>Target Environment: <strong>STG-HAPPIE Admin</strong></div>
                <div>Status Transition Model: <strong>Finite State Machine (FSM)</strong></div>
            </div>
        </div>

        <!-- Metrics Grid -->
        <div class="metrics-grid">
            <div class="card">
                <div class="card-title">Test Pass Rate</div>
                <div class="card-value" style="color: {'var(--accent-green)' if pass_rate == 100 else 'var(--accent-red)'};">{pass_rate:.1f}%</div>
                <small style="color: var(--text-secondary);">{passed_scenarios} / {total_scenarios} Scenarios Passed</small>
            </div>
            <div class="card">
                <div class="card-title">Project Barcode</div>
                <div class="card-value" style="color: var(--accent-blue); font-size: 22px;">{project.get('barcode', 'N/A')}</div>
                <small style="color: var(--text-secondary);">ID: {project.get('id', 'N/A')}</small>
            </div>
            <div class="card">
                <div class="card-title">Final Project Status</div>
                <div class="card-value" style="color: var(--accent-green); font-size: 24px;">{project.get('status', 'Finished')}</div>
                <small style="color: var(--text-secondary);">Locked &bull; State Complete</small>
            </div>
            <div class="card">
                <div class="card-title">Project Value / Budget</div>
                <div class="card-value" style="font-size: 20px; color: var(--accent-purple);">${project.get('project_value', '0.00')}</div>
                <small style="color: var(--text-secondary);">Budget: ${project.get('project_budget', '0.00')}</small>
            </div>
        </div>

        <!-- Two Column Section: Project Particulars & Lifecycle Flowchart -->
        <div class="two-col section">
            <div class="card">
                <div class="section-header">Project Particulars & Relational Binding</div>
                <table class="info-table">
                    <tr><td>Project Barcode</td><td><strong>{project.get('barcode', 'N/A')}</strong></td></tr>
                    <tr><td>Project Name</td><td>{project.get('name', 'N/A')}</td></tr>
                    <tr><td>Customer Name</td><td>{customer.get('display_name', 'N/A')} ({customer.get('barcode', 'C-086')})</td></tr>
                    <tr><td>Reference #</td><td>{project.get('reference_no', 'N/A')}</td></tr>
                    <tr><td>PO Number</td><td>{project.get('po_number', 'N/A')}</td></tr>
                    <tr><td>Project Value</td><td>${project.get('project_value', '0.00')}</td></tr>
                    <tr><td>Project Budget</td><td>${project.get('project_budget', '0.00')}</td></tr>
                    <tr><td>Initial Status</td><td><span class="badge badge-status">Not Started</span></td></tr>
                    <tr><td>Lifecycle Transitions</td><td><code>Not Started &rarr; In Progress &rarr; On Hold &rarr; Finished</code></td></tr>
                </table>
            </div>
            <div class="card">
                <div class="section-header">Verified Finite State Machine Workflow</div>
                <div class="mermaid" style="text-align: center; margin-top: 15px;">
                    {mermaid_chart}
                </div>
            </div>
        </div>

        <!-- Execution Matrix -->
        <div class="section">
            <div class="section-header">Scenario Execution Matrix (10 Core Test Cases)</div>
            <table class="matrix-table">
                <thead>
                    <tr>
                        <th style="width: 35%;">Scenario</th>
                        <th style="width: 12%;">Status</th>
                        <th style="width: 43%;">Verification Details</th>
                        <th style="width: 10%;">Duration</th>
                    </tr>
                </thead>
                <tbody>
                    {scenario_rows}
                </tbody>
            </table>
        </div>

        <!-- Audit History Trail -->
        <div class="section">
            <div class="section-header">Project Audit History Logs (From Detail 'HISTORY' Tab)</div>
            <div class="card" style="padding: 0; overflow: hidden;">
                <table class="matrix-table" style="border: none;">
                    <thead>
                        <tr><th colspan="4">Chronological Event Logs</th></tr>
                    </thead>
                    <tbody>
                        {history_rows}
                    </tbody>
                </table>
            </div>
        </div>

        <!-- Evidence Gallery -->
        <div class="section">
            <div class="section-header">Visual Evidence & Audit Screenshots</div>
            <div class="gallery-grid">
                {gallery_items}
            </div>
        </div>
    </div>

    <!-- Modal for Screenshots -->
    <div id="imgModal" class="modal" onclick="closeModal()">
        <span class="close">&times;</span>
        <div style="text-align: center;">
            <img class="modal-content" id="modalImg">
            <div id="modalCaption" class="modal-caption"></div>
        </div>
    </div>

    <script>
        function openModal(src, title) {{
            const m = document.getElementById('imgModal');
            document.getElementById('modalImg').src = src;
            document.getElementById('modalCaption').innerText = title;
            m.style.display = 'flex';
        }}
        function closeModal() {{
            document.getElementById('imgModal').style.display = 'none';
        }}
    </script>
</body>
</html>
"""
        with open(report_file, "w", encoding="utf-8") as f:
            f.write(html_content)

        print(f"[ProjectCRUDReporter] HTML Report successfully generated at: {report_file}")
        return str(report_file)

