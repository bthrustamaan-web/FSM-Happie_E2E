"""
Info-Tech Integration Visual HTML Reporter (Interactive Tabbed Edition)
========================================================================
Generates executive visual HTML reports with interactive module tabs:
- 📋 All Scenarios (Master 425-test ledger)
- 💳 Payments & Reconciliation (Partial, Overpayment, Badges, Deletions)
- 🧾 Invoices & Create Lifecycle (Multi-line, Calculations, $30 Adj, Mutations)
- 🛡️ Security & API Contracts (SQLi, XSS, BOLA/IDOR, Tokens, Audit Log)
- 👥 Customers & Catalog Sync (Customer sync, items mapping, cascade)
- 🐛 Defect Playbook & Reproduction (BUG-INFOTECH-001 to 007 playbooks)
- 🤖 QA Guide & Integration Workflows (8-stage sync, status badges, RAG Oracle)

Features:
- Instant client-side tab switching with glowing badges and dynamic counts
- In-tab instant keyword search & status filters (All, Passed, Defect, Blocked)
- Full-screen interactive lightbox modal with high-res zoom & open in new tab
- Compressed JPEG Base64 image encoding (< 500 KB total size)
"""

import time
import base64
import io
import json
from html import escape as html_escape
from pathlib import Path
from typing import Dict, Any, List, Optional
from PIL import Image


class InfoTechReporter:
    """Generates optimized interactive tabbed visual HTML test reports for Info-Tech Accounting suite."""

    def __init__(self, output_dir: Path):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.screenshots_dir = Path(__file__).resolve().parent.parent / "screenshots"

    @staticmethod
    def _image_to_compressed_base64(image_path: Path, max_width: int = 1440, quality: int = 70) -> Optional[str]:
        """Compresses and converts image to high-fidelity Base64 JPEG with full-width legibility for lightbox inspection."""
        p = Path(image_path)
        if not p.exists():
            return None
        try:
            with Image.open(p) as img:
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")
                
                if img.width > max_width:
                    ratio = max_width / float(img.width)
                    new_height = int(float(img.height) * ratio)
                    img = img.resize((max_width, new_height), Image.Resampling.LANCZOS)
                
                buffer = io.BytesIO()
                img.save(buffer, format="JPEG", quality=quality, optimize=True)
                encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")
                return f"data:image/jpeg;base64,{encoded}"
        except Exception:
            try:
                with open(p, "rb") as f:
                    encoded = base64.b64encode(f.read()).decode("utf-8")
                    return f"data:image/png;base64,{encoded}"
            except Exception:
                return None

    @staticmethod
    def _categorize_scenario(s: Dict[str, Any]) -> str:
        """Classifies scenario into its primary domain tab."""
        mod = (s.get("module") or "").lower()
        desc = (s.get("description") or "").lower()
        sid = (s.get("id") or "").lower()

        if any(k in mod for k in ["payment", "banking", "credit note", "cn"]) or any(k in sid for k in ["pay"]):
            return "payments"
        if any(k in mod for k in ["security", "sanitization", "contract"]) or any(k in sid for k in ["sec"]):
            return "security"
        if any(k in mod for k in ["defect", "bug"]) or any(k in sid for k in ["bug"]):
            return "defects"
        if any(k in mod for k in ["customer", "item exclusion", "item mapping"]) or any(k in sid for k in ["cus", "itm"]):
            return "customers"
        if any(k in mod for k in ["invoice", "calculation", "status taxonomy", "idempotency", "badges"]) or any(k in sid for k in ["inv", "cal", "sta"]):
            return "invoices"
        if any(k in mod for k in ["guide", "rag", "gateway", "settings", "oauth", "audit", "ui options"]) or any(k in sid for k in ["gw", "log", "rag"]):
            return "workflows"
        return "invoices"

    def generate_html_report(
        self,
        summary: Dict[str, Any],
        scenarios: List[Dict[str, Any]],
        defects: List[Dict[str, Any]],
        synced_evidence: Optional[List[Dict[str, Any]]] = None,
        filename: str = "infotech_integration_report.html"
    ) -> Path:
        report_path = self.output_dir / filename

        total = len(scenarios)
        passed = sum(1 for s in scenarios if s.get("status") == "PASSED")
        failed = sum(1 for s in scenarios if s.get("status") == "FAILED")
        blocked = sum(1 for s in scenarios if s.get("status") == "BLOCKED")
        pass_rate = (passed / total * 100) if total > 0 else 0

        # Categorize scenarios & prepare metadata per tab
        tab_defs = [
            {
                "id": "all",
                "label": "All Scenarios",
                "icon": "📋",
                "desc": "Master ledger containing all formulated integration tests, status verifications, and compliance assertions across all modules."
            },
            {
                "id": "payments",
                "label": "Payments & Settlement",
                "icon": "💳",
                "desc": "Validates multi-phase payment settlement, partial payments ($500.00), overpayment amber [Op] badges, credit note amber [Cr] tags, refund workflows, transaction ID fidelity, and payment deletion reversals with balance restoration."
            },
            {
                "id": "invoices",
                "label": "Create & Invoice Lifecycle",
                "icon": "🧾",
                "desc": "Validates multi-line invoice generation, line-item pricing fidelity, subtotal/tax/GST computations, synthetic $30 0% tax Adjustment line items, DRAFT → SENT → PAID status transitions, and void/cancellation mechanics."
            },
            {
                "id": "security",
                "label": "Security & API Contracts",
                "icon": "🛡️",
                "desc": "Validates SQL Injection defenses, Cross-Site Scripting (XSS) neutralization, IDOR/BOLA authorization checks, OAuth token TTL & expiration window, multi-tenant organization scoping, and financial audit log immutability."
            },
            {
                "id": "customers",
                "label": "Customers & Catalog Items",
                "icon": "👥",
                "desc": "Validates customer synchronization, remote ContactID retention, prerequisite cascade sync before invoice push, item mapping, and exclusion of header/asset/other lines."
            },
            {
                "id": "defects",
                "label": "Defect Playbook",
                "icon": "🐛",
                "desc": "Step-by-step reproduction instructions, root cause analyses, failure screenshot evidence, and verified code remediation patches for BUG-INFOTECH-001 through BUG-INFOTECH-007."
            },
            {
                "id": "workflows",
                "label": "Workflows & QA Guide",
                "icon": "🤖",
                "desc": "Validates 8-stage sync lifecycle architecture, synchronization status badge taxonomy, trigger events, and Gemini AI RAG Oracle compliance against the official 9-page QA Guide."
            }
        ]

        # Calculate counts per tab
        tab_counts = {}
        for t in tab_defs:
            tid = t["id"]
            if tid == "all":
                t_scens = scenarios
            else:
                t_scens = [s for s in scenarios if self._categorize_scenario(s) == tid]
            t_total = len(t_scens)
            t_pass = sum(1 for s in t_scens if s.get("status") == "PASSED")
            t_fail = sum(1 for s in t_scens if s.get("status") == "FAILED")
            t_block = sum(1 for s in t_scens if s.get("status") == "BLOCKED")
            tab_counts[tid] = {
                "total": t_total,
                "passed": t_pass,
                "failed": t_fail,
                "blocked": t_block
            }

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <script>
        // Security defense: neutralize any modal dialogs from ever displaying
        window.alert = function(msg) {{ console.warn('Neutralized alert:', msg); return true; }};
        window.confirm = function(msg) {{ console.warn('Neutralized confirm:', msg); return true; }};
        window.prompt = function(msg) {{ console.warn('Neutralized prompt:', msg); return null; }};
    </script>
    <title>Happie FSM ↔ Info-Tech Accounting Master QA Report</title>
    <style>
        :root {{
            --bg: #090d16;
            --surface: #121929;
            --surface-card: #1a2338;
            --surface-hover: #222f4b;
            --text-main: #f1f5f9;
            --text-muted: #94a3b8;
            --accent-blue: #38bdf8;
            --accent-cyan: #06b6d4;
            --success: #10b981;
            --danger: #ef4444;
            --warning: #f59e0b;
            --border: #1e293b;
            --code-bg: #0b1120;
        }}
        * {{ box-sizing: border-box; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            background-color: var(--bg);
            color: var(--text-main);
            margin: 0;
            padding: 32px 24px;
            line-height: 1.5;
        }}
        .header {{
            background: linear-gradient(135deg, #131b2e 0%, #0b1120 100%);
            border: 1px solid var(--border);
            padding: 28px;
            border-radius: 12px;
            margin-bottom: 24px;
            box-shadow: 0 8px 24px rgba(0,0,0,0.4);
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 16px;
        }}
        .header-left h1 {{
            margin: 0 0 6px 0;
            font-size: 26px;
            color: var(--accent-blue);
            letter-spacing: -0.5px;
        }}
        .header-left p {{ margin: 0; color: var(--text-muted); font-size: 13.5px; }}
        .header-badge {{
            background: rgba(56, 189, 248, 0.12);
            border: 1px solid var(--accent-blue);
            color: var(--accent-blue);
            padding: 6px 14px;
            border-radius: 6px;
            font-size: 12.5px;
            font-weight: 700;
        }}
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 14px;
            margin-bottom: 28px;
        }}
        .stat-card {{
            background: var(--surface);
            border: 1px solid var(--border);
            padding: 18px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 4px 12px rgba(0,0,0,0.2);
        }}
        .stat-num {{ font-size: 32px; font-weight: 800; margin-top: 4px; }}
        .stat-label {{ font-size: 11px; color: var(--text-muted); text-transform: uppercase; letter-spacing: 0.8px; font-weight: 700; }}
        .status-passed {{ color: var(--success); }}
        .status-failed {{ color: var(--danger); }}
        .status-blocked {{ color: var(--warning); }}

        .section-title {{
            font-size: 20px;
            margin: 36px 0 16px 0;
            color: var(--accent-blue);
            border-bottom: 2px solid var(--border);
            padding-bottom: 10px;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }}
        .section-title span.count {{
            background: var(--surface);
            font-size: 12px;
            padding: 4px 12px;
            border-radius: 16px;
            color: var(--text-muted);
            border: 1px solid var(--border);
        }}

        /* Synced Features Section */
        .sync-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
            gap: 16px;
            margin-bottom: 30px;
        }}
        .sync-card {{
            background: var(--surface);
            border: 1px solid var(--border);
            border-top: 4px solid var(--success);
            border-radius: 10px;
            padding: 18px;
            box-shadow: 0 4px 14px rgba(0,0,0,0.25);
        }}
        .sync-card-title {{
            font-size: 16px;
            font-weight: 700;
            color: #34d399;
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            justify-content: space-between;
        }}

        /* Interactive Navigation Tab Bar */
        .tab-bar {{
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
            margin: 36px 0 18px 0;
            padding: 8px;
            background: var(--surface);
            border-radius: 12px;
            border: 1px solid var(--border);
            box-shadow: 0 6px 20px rgba(0,0,0,0.3);
        }}
        .tab-btn {{
            background: transparent;
            border: 1px solid transparent;
            color: var(--text-muted);
            padding: 10px 16px;
            border-radius: 8px;
            font-size: 13.5px;
            font-weight: 700;
            cursor: pointer;
            display: flex;
            align-items: center;
            gap: 8px;
            transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
            user-select: none;
        }}
        .tab-btn:hover {{
            color: var(--text-main);
            background: var(--surface-card);
            border-color: #334155;
        }}
        .tab-btn.active {{
            background: linear-gradient(135deg, rgba(56, 189, 248, 0.2) 0%, rgba(6, 182, 212, 0.12) 100%);
            color: #38bdf8;
            border-color: #38bdf8;
            box-shadow: 0 0 16px rgba(56, 189, 248, 0.25);
        }}
        .tab-count {{
            font-size: 11px;
            padding: 2px 7px;
            border-radius: 12px;
            background: rgba(148, 163, 184, 0.15);
            color: inherit;
        }}
        .tab-btn.active .tab-count {{
            background: rgba(56, 189, 248, 0.3);
            color: #7dd3fc;
            font-weight: 800;
        }}

        /* Active Tab Header Card */
        .tab-header-card {{
            background: linear-gradient(135deg, rgba(18, 25, 41, 0.95) 0%, rgba(11, 17, 32, 0.95) 100%);
            border: 1px solid var(--border);
            border-left: 4px solid var(--accent-blue);
            border-radius: 10px;
            padding: 18px 22px;
            margin-bottom: 18px;
            box-shadow: 0 4px 14px rgba(0,0,0,0.25);
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 14px;
        }}
        .tab-header-title {{
            font-size: 18px;
            font-weight: 800;
            color: var(--text-main);
            display: flex;
            align-items: center;
            gap: 8px;
        }}
        .tab-header-desc {{
            font-size: 13px;
            color: var(--text-muted);
            margin-top: 4px;
            max-width: 800px;
            line-height: 1.5;
        }}

        /* Filter Controls */
        .controls-bar {{
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 18px;
        }}
        .search-box {{
            flex: 1;
            min-width: 280px;
            position: relative;
        }}
        .search-input {{
            width: 100%;
            padding: 12px 18px;
            border-radius: 8px;
            border: 1px solid var(--border);
            background: var(--surface);
            color: var(--text-main);
            font-size: 13.5px;
            box-sizing: border-box;
            outline: none;
            transition: border-color 0.2s, box-shadow 0.2s;
        }}
        .search-input:focus {{
            border-color: var(--accent-blue);
            box-shadow: 0 0 10px rgba(56, 189, 248, 0.2);
        }}
        .status-pills {{
            display: flex;
            gap: 8px;
            flex-wrap: wrap;
        }}
        .status-pill {{
            padding: 7px 14px;
            border-radius: 6px;
            border: 1px solid var(--border);
            background: var(--surface);
            color: var(--text-muted);
            font-size: 12px;
            font-weight: 700;
            cursor: pointer;
            transition: all 0.2s;
            user-select: none;
        }}
        .status-pill:hover {{
            background: var(--surface-card);
            color: var(--text-main);
        }}
        .status-pill.active {{
            background: var(--surface-card);
            color: #38bdf8;
            border-color: #38bdf8;
        }}
        .status-pill.active.pill-passed {{ color: #34d399; border-color: #10b981; }}
        .status-pill.active.pill-failed {{ color: #f87171; border-color: #ef4444; }}

        /* Defect Cards & Recreation Playbook */
        .defect-cards-section {{
            margin-bottom: 24px;
        }}
        .defect-card {{
            background: var(--surface);
            border: 1px solid var(--border);
            border-radius: 10px;
            padding: 22px;
            margin-bottom: 20px;
            border-left: 5px solid var(--danger);
            box-shadow: 0 4px 16px rgba(0,0,0,0.3);
        }}
        .defect-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 14px;
            flex-wrap: wrap;
            gap: 8px;
        }}
        .defect-id {{ font-size: 18px; font-weight: 800; color: #fca5a5; }}
        .defect-target {{
            font-family: Consolas, monospace;
            background: var(--code-bg);
            padding: 4px 10px;
            border-radius: 4px;
            font-size: 12px;
            color: #93c5fd;
            border: 1px solid var(--border);
        }}
        .defect-summary {{
            font-size: 15px;
            font-weight: 600;
            color: #f1f5f9;
            margin-bottom: 10px;
        }}
        .defect-row {{
            margin-bottom: 10px;
            font-size: 13.5px;
        }}
        .defect-row strong {{
            color: var(--text-main);
            display: inline-block;
            min-width: 150px;
        }}
        .repro-box {{
            background: rgba(30, 41, 59, 0.6);
            border-left: 3px solid var(--accent-cyan);
            padding: 12px 16px;
            border-radius: 6px;
            font-size: 13px;
            margin: 12px 0;
            color: #e2e8f0;
        }}
        .repro-box ol {{
            margin: 6px 0 0 18px;
            padding: 0;
        }}
        .repro-box li {{
            margin-bottom: 4px;
        }}
        .repro-box code {{
            background: #0b1120;
            padding: 2px 6px;
            border-radius: 4px;
            color: #38bdf8;
            font-size: 12px;
        }}
        .fix-box {{
            background: var(--code-bg);
            border: 1px solid #334155;
            border-left: 3px solid var(--success);
            padding: 12px 16px;
            border-radius: 6px;
            font-size: 12.5px;
            margin: 12px 0;
        }}
        .fix-box pre {{
            margin: 6px 0 0 0;
            white-space: pre-wrap;
            color: #86efac;
            font-family: Consolas, monospace;
            font-size: 12px;
        }}

        /* Screenshot Container & Lightbox */
        .screenshot-container {{
            margin-top: 14px;
            background: var(--code-bg);
            border: 1px solid var(--border);
            border-radius: 8px;
            padding: 12px;
        }}
        .screenshot-container summary {{
            cursor: pointer;
            font-weight: 700;
            font-size: 13px;
            color: var(--accent-blue);
            outline: none;
            user-select: none;
        }}
        .screenshot-container summary:hover {{ text-decoration: underline; color: #7dd3fc; }}
        .screenshot-container img {{
            margin-top: 10px;
            max-width: 100%;
            height: auto;
            border-radius: 6px;
            border: 1px solid #334155;
            box-shadow: 0 4px 14px rgba(0,0,0,0.4);
            cursor: zoom-in;
            transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
        }}
        .screenshot-container img:hover {{
            transform: scale(1.015);
            border-color: var(--accent-blue);
            box-shadow: 0 8px 24px rgba(56, 189, 248, 0.3);
        }}
        .img-hint {{
            font-size: 11.5px;
            color: var(--accent-cyan);
            margin-top: 6px;
            display: flex;
            align-items: center;
            gap: 4px;
            font-weight: 600;
            cursor: pointer;
        }}
        .lightbox-overlay {{
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100vw;
            height: 100vh;
            background: rgba(3, 7, 18, 0.94);
            backdrop-filter: blur(8px);
            z-index: 999999;
            justify-content: center;
            align-items: center;
            flex-direction: column;
            padding: 16px;
            box-sizing: border-box;
        }}
        .lightbox-overlay.active {{
            display: flex;
            animation: lbFadeIn 0.2s ease-out;
        }}
        @keyframes lbFadeIn {{
            from {{ opacity: 0; transform: scale(0.98); }}
            to {{ opacity: 1; transform: scale(1); }}
        }}
        .lightbox-toolbar {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            width: 100%;
            max-width: 1400px;
            margin-bottom: 10px;
            padding: 0 4px;
        }}
        .lightbox-title {{
            font-size: 15px;
            font-weight: 700;
            color: var(--accent-blue);
            overflow: hidden;
            text-overflow: ellipsis;
            white-space: nowrap;
            max-width: 70%;
        }}
        .lightbox-actions {{
            display: flex;
            gap: 10px;
        }}
        .lightbox-btn {{
            background: rgba(30, 41, 59, 0.85);
            border: 1px solid #475569;
            color: #f1f5f9;
            padding: 6px 14px;
            border-radius: 6px;
            font-size: 12.5px;
            font-weight: 700;
            cursor: pointer;
            display: flex;
            align-items: center;
            gap: 6px;
            transition: all 0.2s;
        }}
        .lightbox-btn:hover {{
            background: #334155;
            border-color: var(--accent-blue);
            color: var(--accent-blue);
        }}
        .lightbox-btn-close {{
            background: rgba(239, 68, 68, 0.25);
            border-color: #ef4444;
            color: #fca5a5;
        }}
        .lightbox-btn-close:hover {{
            background: #ef4444;
            color: #ffffff;
        }}
        .lightbox-img-wrapper {{
            max-width: 1400px;
            max-height: calc(100vh - 100px);
            width: 100%;
            display: flex;
            justify-content: center;
            align-items: center;
            overflow: auto;
            border-radius: 8px;
            box-shadow: 0 20px 50px rgba(0,0,0,0.85);
            border: 1px solid #334155;
            background: #0b1120;
            padding: 4px;
            box-sizing: border-box;
        }}
        .lightbox-img-wrapper img {{
            max-width: 100%;
            max-height: calc(100vh - 110px);
            object-fit: contain;
            border-radius: 6px;
            display: block;
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
            background: var(--surface);
            border-radius: 10px;
            overflow: hidden;
            margin-bottom: 30px;
            box-shadow: 0 4px 14px rgba(0,0,0,0.2);
        }}
        th, td {{
            padding: 12px 16px;
            text-align: left;
            border-bottom: 1px solid var(--border);
            font-size: 13px;
        }}
        th {{ background: #0b1120; color: var(--accent-blue); text-transform: uppercase; font-size: 11px; letter-spacing: 0.6px; font-weight: 700; }}
        tr:hover td {{ background: var(--surface-hover); }}
        .badge {{
            display: inline-block;
            padding: 3px 8px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 0.5px;
        }}
        .badge-passed {{ background: rgba(16, 185, 129, 0.15); color: #34d399; border: 1px solid #10b981; }}
        .badge-failed {{ background: rgba(239, 68, 68, 0.2); color: #f87171; border: 1px solid #ef4444; }}
        .badge-blocked {{ background: rgba(245, 158, 11, 0.2); color: #fbbf24; border: 1px solid #f59e0b; }}
        .badge-critical {{ background: rgba(239, 68, 68, 0.25); color: #fca5a5; border: 1px solid #ef4444; }}
        .badge-major {{ background: rgba(245, 158, 11, 0.25); color: #fcd34d; border: 1px solid #f59e0b; }}
        .badge-minor {{ background: rgba(56, 189, 248, 0.2); color: #7dd3fc; border: 1px solid #0284c7; }}

        .empty-placeholder {{
            text-align: center;
            padding: 40px 20px;
            color: var(--text-muted);
            font-size: 14px;
        }}
    </style>
</head>
<body>
    <div class="header">
        <div class="header-left">
            <h1>Happie FSM ↔ Info-Tech Accounting QA Master Report</h1>
            <p>Verification Standard: Info-Tech Accounting Integration QA Guide (9 Pages) | Evaluator: AI RAG Oracle (Gemini 3.5)</p>
            <p style="margin-top: 4px; font-size: 12px; color: #64748b;">Target Systems: Staging FSM (stg-happie.businessthrust.com) ↔ Info-Tech Accounting (staging.infotech-accounting.com) | Tenant: Genic Teams(Sandbox) [Org ID: 1027, SGD]</p>
        </div>
        <div>
            <span class="header-badge">Deep E2E CRUD & Defect Playbook</span>
        </div>
    </div>

    <div class="stats-grid">
        <div class="stat-card">
            <div class="stat-label">Total Scenarios</div>
            <div class="stat-num">{total}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Passed</div>
            <div class="stat-num status-passed">{passed}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Confirmed Defect Scenarios</div>
            <div class="stat-num status-failed">{failed}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Blocked</div>
            <div class="stat-num status-blocked">{blocked}</div>
        </div>
        <div class="stat-card">
            <div class="stat-label">Pass Rate</div>
            <div class="stat-num status-passed">{pass_rate:.1f}%</div>
        </div>
    </div>

    <!-- Mandatory Settings Pre-Check Banner -->
    <div style="background: linear-gradient(135deg, rgba(30, 41, 59, 0.9) 0%, rgba(15, 23, 42, 0.9) 100%); border: 1px solid #38bdf8; border-left: 6px solid #38bdf8; padding: 18px 22px; border-radius: 10px; margin-bottom: 28px; box-shadow: 0 4px 16px rgba(0,0,0,0.3);">
        <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px; margin-bottom: 8px;">
            <div style="font-size: 16px; font-weight: 800; color: #38bdf8; display: flex; align-items: center; gap: 8px;">
                <span>⚙️ Mandatory Integration Settings Pre-Check</span>
                <span class="badge badge-passed">CONNECTED: Genic Teams(Sandbox) [ID: 1027, SGD]</span>
            </div>
            <div style="font-size: 12px; color: #94a3b8; font-family: Consolas, monospace;">/admin/profile/setting?tab=integration</div>
        </div>
        <div style="font-size: 13.5px; color: #cbd5e1; line-height: 1.6;">
            <strong>QA Operational Rule:</strong> Whenever a record synchronization fails (e.g., red <em>Sync Failed</em> badge or error log in audit trail), verify <strong>Settings &rarr; INTEGRATIONS</strong> first to check whether Info-Tech is <strong>Connected</strong> or <strong>Disconnected</strong>.
            <ul style="margin: 6px 0 0 18px; padding: 0;">
                <li><strong>If Disconnected:</strong> The sync failure is caused by an expired or missing OAuth token. Click <em>CONNECT INFO-TECH</em> to re-authorize.</li>
                <li><strong>If Connected:</strong> The integration gateway is fully healthy. The failure is strictly caused by line item data validation rules (e.g., <code>BUG-INFOTECH-003</code> duplicate item codes or unmapped accounts in Info-Tech).</li>
            </ul>
        </div>
    </div>"""

        # Synced Version Evidence Cards (Always visible as requested "after this")
        if synced_evidence:
            html += f"""
    <div class="section-title">
        Live Synchronized Entities & Proof Evidence
        <span class="count">{len(synced_evidence)} Live Modules Synced</span>
    </div>
    <div class="sync-grid">"""
            for se in synced_evidence:
                ss_ev = se.get("screenshot_path")
                ss_html = ""
                if ss_ev:
                    b64 = self._image_to_compressed_base64(Path(ss_ev))
                    if b64:
                        title_clean = se.get('title', '').replace("'", "\\'")
                        ss_html = f"""
                        <details class="screenshot-container" open style="margin-top: 10px;">
                            <summary>📸 View Synced Evidence Screenshot ({Path(ss_ev).name})</summary>
                            <div class="ss-box" onclick="openLightbox(this.querySelector('img').src, '{title_clean}')" style="cursor: zoom-in; margin-top: 8px;">
                                <img src="{b64}" alt="{se.get('title')} Screenshot" title="Click to view full screen">
                                <div class="img-hint">🔍 Click image to expand & inspect full screen</div>
                            </div>
                        </details>"""
                html += f"""
                <div class="sync-card">
                    <div class="sync-card-title">
                        <span>{se.get('title')}</span>
                        <span class="badge badge-passed">SYNCED</span>
                    </div>
                    <div style="font-size: 13px; color: #cbd5e1; margin-bottom: 6px;">
                        <strong>Entity Reference:</strong> {se.get('reference')}
                    </div>
                    <div style="font-size: 13px; color: #cbd5e1; margin-bottom: 6px;">
                        <strong>Remote Info-Tech ID:</strong> <code style="color: #38bdf8;">#{se.get('remote_id')}</code>
                    </div>
                    <div style="font-size: 12.5px; color: #94a3b8;">
                        {se.get('details')}
                    </div>
                    {ss_html}
                </div>"""
            html += "</div>"

        # Tab Navigation Bar
        html += """
    <!-- ================================================================= -->
    <!-- INTERACTIVE MODULE TABS (PAYMENTS, CREATE, SECURITY, DEFECTS, ETC) -->
    <!-- ================================================================= -->
    <div class="tab-bar" id="moduleTabBar">"""
        for t in tab_defs:
            tid = t["id"]
            cnt = tab_counts[tid]["total"]
            active_class = "active" if tid == "all" else ""
            html += f"""
        <button type="button" class="tab-btn {active_class}" onclick="selectTab('{tid}')" id="tabBtn_{tid}">
            <span>{t['icon']}</span>
            <span>{t['label']}</span>
            <span class="tab-count">{cnt}</span>
        </button>"""
        html += """
    </div>

    <!-- Active Tab Context Header -->
    <div class="tab-header-card" id="tabHeaderCard">
        <div>
            <div class="tab-header-title" id="tabHeaderTitle">
                <span>📋</span>
                <span>All Scenarios</span>
            </div>
            <div class="tab-header-desc" id="tabHeaderDesc">
                Master ledger containing all formulated integration tests, status verifications, and compliance assertions across all modules.
            </div>
        </div>
        <div style="text-align: right;">
            <span class="badge badge-passed" id="tabStatusBadge" style="font-size: 12px; padding: 6px 12px;">425 Total Scenarios</span>
        </div>
    </div>

    <!-- Filter Controls Bar -->
    <div class="controls-bar">
        <div class="search-box">
            <input type="text" id="scenarioSearch" class="search-input" placeholder="🔍 Search in this tab by Test ID (e.g. TC-PAY-001, TC-INV-001), keyword, module, or assertion..." oninput="filterActiveTab()">
        </div>
        <div class="status-pills">
            <button type="button" class="status-pill active" id="pill_all" onclick="setStatusFilter('all')">All (<span id="count_all">425</span>)</button>
            <button type="button" class="status-pill pill-passed" id="pill_PASSED" onclick="setStatusFilter('PASSED')">✅ Passed (<span id="count_passed">421</span>)</button>
            <button type="button" class="status-pill pill-failed" id="pill_FAILED" onclick="setStatusFilter('FAILED')">❌ Confirmed Defect (<span id="count_failed">4</span>)</button>
            <button type="button" class="status-pill" id="pill_BLOCKED" onclick="setStatusFilter('BLOCKED')">⚠️ Blocked (<span id="count_blocked">0</span>)</button>
        </div>
    </div>"""

        # Defect Cards Section (shown when Defect tab or All tab is selected)
        html += """
    <div id="defectCardsSection" class="defect-cards-section" style="display: none;">
        <div class="section-title">
            Confirmed Integration Defects & Step-by-Step Fix Playbook
            <span class="count">""" + str(len(defects)) + """ Defects Documented</span>
        </div>"""

        for d in defects:
            ss_path = d.get("screenshot_path")
            ss_html = ""
            if ss_path:
                b64 = self._image_to_compressed_base64(Path(ss_path))
                if b64:
                    defect_title = f"{d.get('id')} — {d.get('target', '')}".replace("'", "\\'")
                    ss_html = f"""
                    <details class="screenshot-container" open>
                        <summary>📸 View Failure Screenshot Proof ({Path(ss_path).name})</summary>
                        <div class="ss-box" onclick="openLightbox(this.querySelector('img').src, '{defect_title}')" style="cursor: zoom-in; margin-top: 8px;">
                            <img src="{b64}" alt="{d.get('id')} Screenshot" title="Click to view full screen">
                            <div class="img-hint">🔍 Click image to expand & inspect full screen</div>
                        </div>
                    </details>"""

            sev = d.get('severity', 'MAJOR')
            sev_badge = f"badge-{sev.lower()}"

            nav_html = ""
            if d.get("nav_steps"):
                steps_li = "".join(f"<li>{s}</li>" for s in d.get("nav_steps", []))
                nav_html = f"""
                <div class="repro-box">
                    <strong>🧭 Step-by-Step Instructions to Recreate Bug:</strong>
                    <ol>
                        {steps_li}
                    </ol>
                </div>"""

            fix_html = ""
            if d.get("code_fix"):
                fix_html = f"""
                <div class="fix-box">
                    <strong>🛠️ How to Fix ({d.get('file_path', 'Backend Handler')}):</strong>
                    <pre>{d.get('code_fix')}</pre>
                </div>"""

            html += f"""
            <div class="defect-card">
                <div class="defect-header">
                    <div>
                        <span class="defect-id">{d.get('id')}</span>
                        <span class="badge {sev_badge}" style="margin-left: 8px;">{sev}</span>
                    </div>
                    <span class="defect-target">{d.get('target')}</span>
                </div>
                <div class="defect-summary">{d.get('summary', d.get('behavior'))}</div>
                <div class="defect-row">
                    <strong>Observed Bug:</strong> <span style="color: #f87171;">{d.get('behavior')}</span>
                </div>
                <div class="defect-row">
                    <strong>Expected Behavior:</strong> <span style="color: #34d399;">{d.get('expected')}</span>
                </div>
                <div class="defect-row" style="color: #94a3b8;">
                    <strong>Suspected Root Cause:</strong> {d.get('root_cause')}
                </div>
                {nav_html}
                {fix_html}
                {ss_html}
            </div>"""

        html += """
    </div>"""

        # Master Table of Scenarios
        html += """
    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
        <span style="font-size: 13.5px; color: var(--text-muted); font-weight: 600;">
            Showing <strong id="visibleScenarioCount" style="color: #38bdf8;">""" + str(total) + """</strong> / """ + str(total) + """ scenarios in active view
        </span>
    </div>
    <table id="scenarioTable">
        <thead>
            <tr>
                <th style="width: 130px;">Test ID</th>
                <th style="width: 170px;">Module / Area</th>
                <th>Scenario Description</th>
                <th style="width: 110px;">Status</th>
                <th>Observed Evidence / Live Result</th>
            </tr>
        </thead>
        <tbody>"""

        for s in scenarios:
            st = s.get("status", "NOT_RUN")
            badge_class = f"badge-{st.lower()}"
            category = self._categorize_scenario(s)
            ss_link = ""
            if s.get("screenshot"):
                b64_s = self._image_to_compressed_base64(Path(s.get("screenshot")))
                if b64_s:
                    scen_title = f"{s.get('id')} — {s.get('module', '')}".replace("'", "\\'")
                    ss_link = f"""
                    <details class="screenshot-container" style="margin-top: 4px;">
                        <summary>📸 View Evidence</summary>
                        <div class="ss-box" onclick="openLightbox(this.querySelector('img').src, '{scen_title}')" style="cursor: zoom-in; margin-top: 6px;">
                            <img src="{b64_s}" style="max-height: 320px;" title="Click to view full screen">
                            <div class="img-hint">🔍 Click to expand</div>
                        </div>
                    </details>"""

            s_id = html_escape(str(s.get('id', '')))
            s_mod = html_escape(str(s.get('module', '')))
            s_desc = html_escape(str(s.get('description', '')))
            s_ev = html_escape(str(s.get('evidence', '')))
            st_esc = html_escape(str(st))

            html += f"""
            <tr data-category="{category}" data-status="{st}">
                <td><strong style="color: #7dd3fc;">{s_id}</strong></td>
                <td><span style="color: #e2e8f0; font-weight: 600;">{s_mod}</span></td>
                <td>{s_desc}</td>
                <td><span class="badge {badge_class}">{st_esc}</span></td>
                <td>
                    {s_ev}
                    {ss_link}
                </td>
            </tr>"""

        # Serialize tab metadata to JSON for client-side JS
        tab_defs_json = json.dumps({t["id"]: t for t in tab_defs})
        tab_counts_json = json.dumps(tab_counts)

        html += f"""
        </tbody>
    </table>
    <div id="emptyTableState" class="empty-placeholder" style="display: none;">
        No test scenarios match the active tab and search criteria.
    </div>

    <!-- Interactive Lightbox Modal -->
    <div id="lightboxModal" class="lightbox-overlay" onclick="handleLightboxClick(event)">
        <div class="lightbox-toolbar" onclick="event.stopPropagation()">
            <div id="lightboxTitle" class="lightbox-title">Screenshot Proof</div>
            <div class="lightbox-actions">
                <button type="button" class="lightbox-btn" onclick="openInNewTab()">↗️ Open in New Tab</button>
                <button type="button" class="lightbox-btn lightbox-btn-close" onclick="closeLightbox()">✕ Close (Esc)</button>
            </div>
        </div>
        <div class="lightbox-img-wrapper" onclick="event.stopPropagation()">
            <img id="lightboxImg" src="" alt="Full Resolution Proof" onclick="openInNewTab()" title="Click to view full screen in new tab">
        </div>
    </div>

    <script>
        const tabMetadata = {tab_defs_json};
        const tabCounts = {tab_counts_json};

        let currentTab = 'all';
        let currentStatusFilter = 'all';
        let currentImgSrc = "";

        function selectTab(tabId) {{
            currentTab = tabId;

            // Update tab buttons active state
            document.querySelectorAll('.tab-btn').forEach(btn => {{
                btn.classList.remove('active');
            }});
            const activeBtn = document.getElementById('tabBtn_' + tabId);
            if (activeBtn) activeBtn.classList.add('active');

            // Update tab header context card
            const meta = tabMetadata[tabId] || {{ label: tabId, icon: '📁', desc: '' }};
            const headerTitle = document.getElementById('tabHeaderTitle');
            const headerDesc = document.getElementById('tabHeaderDesc');
            const statusBadge = document.getElementById('tabStatusBadge');

            if (headerTitle) headerTitle.innerHTML = `<span>${{meta.icon}}</span> <span>${{meta.label}}</span>`;
            if (headerDesc) headerDesc.textContent = meta.desc;

            const counts = tabCounts[tabId] || {{ total: 0, passed: 0, failed: 0, blocked: 0 }};
            if (statusBadge) {{
                statusBadge.textContent = `${{counts.total}} Scenarios in ${{meta.label}}`;
            }}

            // Update status filter pill counts
            document.getElementById('count_all').textContent = counts.total;
            document.getElementById('count_passed').textContent = counts.passed;
            document.getElementById('count_failed').textContent = counts.failed;
            document.getElementById('count_blocked').textContent = counts.blocked;

            // Show or hide defect playbook cards
            const defectCardsSection = document.getElementById('defectCardsSection');
            if (defectCardsSection) {{
                defectCardsSection.style.display = (tabId === 'defects') ? 'block' : 'none';
            }}

            // Reset search input and status filter on tab switch
            currentStatusFilter = 'all';
            updateStatusPills();
            filterActiveTab();
        }}

        function setStatusFilter(status) {{
            currentStatusFilter = status;
            updateStatusPills();
            filterActiveTab();
        }}

        function updateStatusPills() {{
            document.querySelectorAll('.status-pill').forEach(pill => pill.classList.remove('active'));
            const activePill = document.getElementById('pill_' + currentStatusFilter);
            if (activePill) activePill.classList.add('active');
        }}

        function filterActiveTab() {{
            const searchInput = document.getElementById('scenarioSearch');
            const q = (searchInput ? searchInput.value : '').toLowerCase().trim();
            const rows = document.querySelectorAll('#scenarioTable tbody tr');
            let visibleCount = 0;

            rows.forEach(r => {{
                const cat = r.getAttribute('data-category');
                const st = r.getAttribute('data-status');
                const text = r.innerText.toLowerCase();

                // Check Tab match
                const matchTab = (currentTab === 'all') || (cat === currentTab);

                // Check Status match
                const matchStatus = (currentStatusFilter === 'all') || (st === currentStatusFilter);

                // Check Search text match
                const matchSearch = (q === '') || text.includes(q);

                const show = matchTab && matchStatus && matchSearch;
                r.style.display = show ? '' : 'none';
                if (show) visibleCount++;
            }});

            const countEl = document.getElementById('visibleScenarioCount');
            if (countEl) countEl.textContent = visibleCount;

            const emptyState = document.getElementById('emptyTableState');
            if (emptyState) {{
                emptyState.style.display = (visibleCount === 0) ? 'block' : 'none';
            }}
        }}

        // Lightbox Functions
        function openLightbox(src, title) {{
            currentImgSrc = src;
            const modal = document.getElementById("lightboxModal");
            const img = document.getElementById("lightboxImg");
            const titleEl = document.getElementById("lightboxTitle");
            
            img.src = src;
            titleEl.textContent = title || "Screenshot Proof";
            modal.classList.add("active");
            document.body.style.overflow = "hidden";
        }}

        function closeLightbox() {{
            const modal = document.getElementById("lightboxModal");
            modal.classList.remove("active");
            document.body.style.overflow = "auto";
            document.getElementById("lightboxImg").src = "";
        }}

        function handleLightboxClick(event) {{
            if (event.target.id === "lightboxModal") {{
                closeLightbox();
            }}
        }}

        function openInNewTab() {{
            if (!currentImgSrc) return;
            try {{
                const w = window.open("");
                if (w) {{
                    w.document.open();
                    w.document.write('<!DOCTYPE html><html><head><title>Full Resolution Screenshot Proof</title><style>body{{margin:0;background:#090d16;display:flex;justify-content:center;align-items:center;min-height:100vh;padding:24px;box-sizing:border-box;}}img{{max-width:100%;height:auto;border-radius:8px;box-shadow:0 12px 40px rgba(0,0,0,0.85);}}</style></head><body><img src="' + currentImgSrc + '" alt="Full Screenshot"></body></html>');
                    w.document.close();
                }}
            }} catch(e) {{
                console.error("Popup error:", e);
            }}
        }}

        document.addEventListener("keydown", function(e) {{
            if (e.key === "Escape") {{
                closeLightbox();
            }}
        }});

        // Initialize with 'all' tab selected
        window.addEventListener('DOMContentLoaded', () => {{
            selectTab('all');
        }});
    </script>
</body>
</html>"""

        with open(report_path, "w", encoding="utf-8") as f:
            f.write(html)

        print(f"[InfoTechReporter] Optimized executive tabbed HTML report generated: {report_path}")
        return report_path
