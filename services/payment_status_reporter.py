"""
Payment Multi-Status Visual HTML Reporter
=========================================
Generates visual HTML report demonstrating cross-module payment visibility
across all invoice payment lifecycle statuses:
- Status 1: UNPAID -> PARTIALLY PAID (Partial Payment Visibility)
- Status 2: PARTIALLY PAID -> PAID (Full Settlement Visibility)
- Status 3: PAID -> OVERPAYMENT (Surplus Prepayment Visibility)
- Reconciliation & Cross-Module 360° Audit
"""

import time
from pathlib import Path
from typing import Dict, Any, List


class PaymentStatusReporter:
    """Generates visual HTML test reports for multi-status payment verification."""

    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_report(self, ctx: Dict[str, Any]) -> Path:
        """Generates self-contained HTML report."""
        report_path = self.output_dir / "payment_multi_status_report.html"
        scenarios = ctx.get("scenarios", [])
        total = len(scenarios)
        passed = sum(1 for s in scenarios if s.get("passed", False))
        pass_rate = f"{(passed / total * 100):.1f}%" if total > 0 else "0%"

        invoice_no = ctx.get("invoice_no", "N/A")
        customer_name = ctx.get("customer_name", "N/A")
        payments = ctx.get("payments", [])
        total_paid = sum(p.get("amount", 0.0) for p in payments)

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Multi-Status Payment Cross-Module Visibility Report</title>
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
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 16px;
            margin-bottom: 24px;
        }}
        .card {{
            background: var(--bg-secondary);
            padding: 18px;
            border-radius: 10px;
            border: 1px solid var(--border);
        }}
        .card-title {{ font-size: 13px; color: var(--text-secondary); text-transform: uppercase; margin-bottom: 6px; }}
        .card-value {{ font-size: 24px; font-weight: bold; color: var(--accent-green); }}
        
        .lifecycle-grid {{
            display: grid;
            grid-template-columns: repeat(3, 1fr);
            gap: 16px;
            margin-bottom: 24px;
        }}
        .status-box {{
            background: #131d31;
            padding: 16px;
            border-radius: 8px;
            border-left: 4px solid var(--accent-blue);
        }}
        .status-box.partial {{ border-left-color: var(--accent-orange); }}
        .status-box.paid {{ border-left-color: var(--accent-green); }}
        .status-box.overpayment {{ border-left-color: var(--accent-purple); }}
        
        table {{
            width: 100%;
            border-collapse: collapse;
            background: var(--bg-secondary);
            border-radius: 10px;
            overflow: hidden;
            border: 1px solid var(--border);
            margin-bottom: 24px;
        }}
        th, td {{
            padding: 12px 16px;
            text-align: left;
            border-bottom: 1px solid var(--border);
        }}
        th {{ background: #243247; color: var(--accent-blue); font-size: 13px; }}
        tr:last-child td {{ border-bottom: none; }}
        .badge-pass {{
            background: rgba(52, 211, 153, 0.2);
            color: var(--accent-green);
            padding: 4px 8px;
            border-radius: 6px;
            font-weight: 600;
            font-size: 12px;
        }}
        .badge-fail {{
            background: rgba(248, 113, 113, 0.2);
            color: var(--accent-red);
            padding: 4px 8px;
            border-radius: 6px;
            font-weight: 600;
            font-size: 12px;
        }}
        .chip {{
            background: #0f172a;
            padding: 2px 8px;
            border-radius: 12px;
            font-size: 12px;
            border: 1px solid var(--border);
        }}
        .code {{
            background: #0f172a;
            padding: 2px 6px;
            border-radius: 4px;
            font-family: monospace;
            color: #e2e8f0;
            font-size: 12px;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>📊 Multi-Status Payment Visibility in Payment Section</h1>
        <p style="margin: 0; color: var(--text-secondary);">
            Cross-Module Verification: Validating that payments made across all Invoice statuses
            (<strong>PARTIALLY PAID</strong>, <strong>PAID</strong>, and <strong>OVERPAYMENT</strong>)
            are tracked and visible in the Payment module table and detail views.
        </p>
    </div>

    <div class="metrics-grid">
        <div class="card">
            <div class="card-title">Test Pass Rate</div>
            <div class="card-value">{pass_rate}</div>
            <small style="color: var(--text-secondary);">{passed} / {total} Scenarios Passed</small>
        </div>
        <div class="card">
            <div class="card-title">Target Invoice</div>
            <div class="card-value" style="color: var(--accent-blue); font-size: 20px;">{invoice_no}</div>
            <small style="color: var(--text-secondary);">{customer_name}</small>
        </div>
        <div class="card">
            <div class="card-title">Total Payments Tracked</div>
            <div class="card-value" style="color: #34d399; font-size: 20px;">${total_paid:.2f}</div>
            <small style="color: var(--text-secondary);">{len(payments)} Installment Records in Payment Section</small>
        </div>
    </div>

    <!-- Status Breakdown Cards -->
    <h3 style="color: var(--accent-blue); margin-bottom: 12px;">Invoice Status $\to$ Payment Module Synchronization</h3>
    <div class="lifecycle-grid">
        <div class="status-box partial">
            <h4 style="margin: 0 0 6px 0; color: var(--accent-orange);">1. Status: PARTIALLY PAID</h4>
            <p style="font-size: 13px; color: var(--text-secondary); margin: 0 0 8px 0;">Partial installment paid against invoice.</p>
            <div class="chip">Recorded in Payment Table</div>
            <p style="font-size: 13px; margin: 8px 0 0 0;"><strong>Visible Mode:</strong> Cash / Installment</p>
        </div>
        <div class="status-box paid">
            <h4 style="margin: 0 0 6px 0; color: var(--accent-green);">2. Status: PAID (Settlement)</h4>
            <p style="font-size: 13px; color: var(--text-secondary); margin: 0 0 8px 0;">Remaining balance paid to $0.00.</p>
            <div class="chip">Recorded in Payment Table</div>
            <p style="font-size: 13px; margin: 8px 0 0 0;"><strong>Visible Mode:</strong> Bank Transfer</p>
        </div>
        <div class="status-box overpayment">
            <h4 style="margin: 0 0 6px 0; color: var(--accent-purple);">3. Status: OVERPAYMENT</h4>
            <p style="font-size: 13px; color: var(--text-secondary); margin: 0 0 8px 0;">Surplus prepaid buffer recorded.</p>
            <div class="chip">Recorded in Payment Table</div>
            <p style="font-size: 13px; margin: 8px 0 0 0;"><strong>Visible Mode:</strong> Surplus Prepayment</p>
        </div>
    </div>

    <!-- Detailed Scenarios Table -->
    <h3 style="color: var(--accent-blue); margin-bottom: 12px;">Test Scenarios & Assertions</h3>
    <table>
        <thead>
            <tr>
                <th>Test Scenario</th>
                <th>Status</th>
                <th>Key Verification Details</th>
                <th>Duration</th>
            </tr>
        </thead>
        <tbody>
"""
        for sc in scenarios:
            badge = '<span class="badge-pass">PASSED</span>' if sc.get("passed") else '<span class="badge-fail">FAILED</span>'
            html += f"""
            <tr>
                <td><strong>{sc.get('name')}</strong><br><small style="color: var(--text-secondary);">{sc.get('description')}</small></td>
                <td>{badge}</td>
                <td><span class="code">{sc.get('details')}</span></td>
                <td>{sc.get('duration', '0.0s')}</td>
            </tr>
"""

        html += """
        </tbody>
    </table>
</body>
</html>
"""
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(html)

        print(f"[PaymentStatusReporter] HTML Report generated at: {report_path}")
        return report_path

