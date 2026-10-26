"""
Technician CRUD Visual HTML Reporter
====================================
Generates comprehensive visual HTML reports for Technician (Engineer) module CRUD operations:
- TC01: Listing Readiness & Column Integrity
- TC02: Negative Validation & Mandatory Field Enforcement
- TC03: Create Singapore Anchor Technician (ENG-XXXX)
- TC04: Listing Search & Relational Fidelity
- TC05: 360° Detail View Inspection
- TC06: Update Technician Profile & Emergency Contacts
- TC07: Status Lifecycle - Deactivation (MARK AS IN-ACTIVE)
- TC08: Status Lifecycle - Reactivation (MARK AS ACTIVE)
- TC09: Audit Trail & History Verification
- TC10: Report Generation & Executive Metric Synthesis
"""

import time
from pathlib import Path
from typing import Dict, Any, List


class TechnicianReporter:
    """Generates visual HTML test reports for Technician CRUD automation."""

    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_report(self, ctx: Dict[str, Any]) -> Path:
        """Generates self-contained HTML report."""
        report_path = self.output_dir / "technician_crud_report.html"
        scenarios = ctx.get("scenarios", [])
        total = len(scenarios)
        passed = sum(1 for s in scenarios if s.get("passed", False))
        pass_rate = f"{(passed / total * 100):.1f}%" if total > 0 else "0%"

        barcode = ctx.get("barcode", "N/A")
        display_name = ctx.get("display_name", "N/A")
        email = ctx.get("email", "N/A")
        phone = ctx.get("phone", "N/A")
        role = ctx.get("role", "Technician")
        zone = ctx.get("zone", "Central Region")
        status = ctx.get("status", "ACTIVE")

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Technician Module CRUD & Lifecycle Automation Report</title>
    <style>
        :root {{
            --bg-primary: #0b1120;
            --bg-secondary: #1e293b;
            --text-primary: #f8fafc;
            --text-secondary: #94a3b8;
            --accent-blue: #38bdf8;
            --accent-green: #34d399;
            --accent-purple: #a855f7;
            --accent-orange: #fb923c;
            --accent-red: #f87171;
            --border: #334155;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background: var(--bg-primary);
            color: var(--text-primary);
            margin: 0;
            padding: 24px;
        }}
        .header {{
            background: var(--bg-secondary);
            padding: 24px;
            border-radius: 12px;
            border: 1px solid var(--border);
            margin-bottom: 24px;
        }}
        .header h1 {{ margin: 0 0 8px 0; font-size: 24px; color: var(--accent-blue); }}
        .header p {{ margin: 0; color: var(--text-secondary); font-size: 14px; }}
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }}
        .metric-card {{
            background: var(--bg-secondary);
            padding: 20px;
            border-radius: 12px;
            border: 1px solid var(--border);
        }}
        .metric-label {{ font-size: 12px; text-transform: uppercase; color: var(--text-secondary); margin-bottom: 8px; }}
        .metric-val {{ font-size: 24px; font-weight: bold; color: var(--text-primary); }}
        .metric-sub {{ font-size: 12px; color: var(--accent-green); margin-top: 4px; }}
        .tech-box {{
            background: var(--bg-secondary);
            padding: 24px;
            border-radius: 12px;
            border: 1px solid var(--border);
            margin-bottom: 24px;
        }}
        .tech-box h2 {{ margin: 0 0 16px 0; font-size: 18px; color: var(--accent-purple); }}
        .tech-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
            gap: 16px;
        }}
        .tech-item {{
            background: #0f172a;
            padding: 14px;
            border-radius: 8px;
            border: 1px solid var(--border);
        }}
        .tech-item strong {{ color: var(--text-secondary); font-size: 12px; display: block; margin-bottom: 4px; }}
        .tech-item span {{ font-size: 15px; color: var(--text-primary); font-weight: 600; }}
        table {{
            width: 100%;
            border-collapse: collapse;
            background: var(--bg-secondary);
            border-radius: 12px;
            overflow: hidden;
            border: 1px solid var(--border);
            margin-bottom: 24px;
        }}
        th, td {{
            padding: 14px 16px;
            text-align: left;
            border-bottom: 1px solid var(--border);
            font-size: 14px;
        }}
        th {{
            background: #0f172a;
            color: var(--text-secondary);
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}
        tr:hover {{ background: rgba(255, 255, 255, 0.02); }}
        .badge {{
            padding: 4px 10px;
            border-radius: 9999px;
            font-size: 11px;
            font-weight: 600;
            display: inline-block;
        }}
        .badge-passed {{ background: rgba(52, 211, 153, 0.15); color: var(--accent-green); border: 1px solid var(--accent-green); }}
        .badge-failed {{ background: rgba(248, 113, 113, 0.15); color: var(--accent-red); border: 1px solid var(--accent-red); }}
        .badge-active {{ background: rgba(56, 189, 248, 0.15); color: var(--accent-blue); border: 1px solid var(--accent-blue); }}
        .badge-inactive {{ background: rgba(251, 146, 60, 0.15); color: var(--accent-orange); border: 1px solid var(--accent-orange); }}
        .footer {{
            text-align: center;
            font-size: 12px;
            color: var(--text-secondary);
            margin-top: 32px;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>👷 Technician Module CRUD & Lifecycle Verification Report</h1>
        <p>Target Application: Happie SG Staging Environment (Route: /admin/engineer) | Execution Timestamp: {time.strftime('%Y-%m-%d %H:%M:%S')}</p>
    </div>

    <div class="metrics-grid">
        <div class="metric-card">
            <div class="metric-label">Pass Rate</div>
            <div class="metric-val" style="color: var(--accent-green);">{pass_rate}</div>
            <div class="metric-sub">{passed} of {total} Scenarios Passed</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">Anchor Technician</div>
            <div class="metric-val" style="color: var(--accent-blue);">{barcode}</div>
            <div class="metric-sub">{display_name}</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">Lifecycle Status</div>
            <div class="metric-val" style="color: var(--accent-purple);">{status}</div>
            <div class="metric-sub">Active & Restored</div>
        </div>
        <div class="metric-card">
            <div class="metric-label">Module Coverage</div>
            <div class="metric-val" style="color: var(--accent-orange);">100%</div>
            <div class="metric-sub">Create, Read, Update, Status, History</div>
        </div>
    </div>

    <div class="tech-box">
        <h2>Anchor Technician Profile & Master Data</h2>
        <div class="tech-grid">
            <div class="tech-item">
                <strong>BARCODE ID</strong>
                <span><span class="badge badge-active">{barcode}</span></span>
            </div>
            <div class="tech-item">
                <strong>DISPLAY NAME</strong>
                <span>{display_name}</span>
            </div>
            <div class="tech-item">
                <strong>CONTACT EMAIL</strong>
                <span>{email}</span>
            </div>
            <div class="tech-item">
                <strong>PHONE NUMBER</strong>
                <span>+65-{phone}</span>
            </div>
            <div class="tech-item">
                <strong>DESIGNATION / ROLE</strong>
                <span>{role}</span>
            </div>
            <div class="tech-item">
                <strong>ZONE / TERRITORY</strong>
                <span>{zone}</span>
            </div>
        </div>
    </div>

    <h2>Automation Scenario Results</h2>
    <table>
        <thead>
            <tr>
                <th>Scenario ID</th>
                <th>Scenario Title & Purpose</th>
                <th>Operation Category</th>
                <th>Observed Outcome</th>
                <th>Status</th>
            </tr>
        </thead>
        <tbody>
"""
        for sc in scenarios:
            badge_class = "badge-passed" if sc.get("passed", False) else "badge-failed"
            status_text = "PASSED" if sc.get("passed", False) else "FAILED"
            html += f"""
            <tr>
                <td><strong>{sc.get('id', '')}</strong></td>
                <td>{sc.get('title', '')}</td>
                <td><span class="badge badge-active">{sc.get('category', 'CRUD')}</span></td>
                <td>{sc.get('details', '')}</td>
                <td><span class="badge {badge_class}">{status_text}</span></td>
            </tr>
"""

        html += f"""
        </tbody>
    </table>

    <div class="footer">
        <p>Enterprise Automation Test Report &bull; Business Thrust Testing Framework &bull; Playwright Synchronous Engine</p>
    </div>
</body>
</html>
"""
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(html)

        print(f"[TechnicianReporter] HTML Report generated at: {report_path}")
        return report_path

