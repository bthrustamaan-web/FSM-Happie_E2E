"""
Execution Video Proof Reporter
==============================
Tracks recorded Playwright browser execution videos (.webm) in
`reports/video_manifest.json` and builds `reports/video_proof_report.html`
for embedded playback inside the Master Enterprise QA Cockpit.
"""

import html
import json
import time
from pathlib import Path
from typing import Any, Dict, List


class VideoReporter:
    """Manages test execution video manifests and builds the HTML Video Proof gallery."""

    def __init__(self, reports_dir: Path):
        self.reports_dir = Path(reports_dir)
        self.videos_dir = self.reports_dir / "videos"
        self.manifest_path = self.reports_dir / "video_manifest.json"
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.videos_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def classify_suite(nodeid: str) -> str:
        """Maps a pytest nodeid to a Master Cockpit category: crud, exports, infotech, or other."""
        low = (nodeid or "").replace("\\", "/").lower()
        if "export" in low:
            return "exports"
        if "/infotech/" in low or "infotech" in low:
            return "infotech"
        if "_crud" in low or any(
            f"/{m}/" in low
            for m in (
                "customer",
                "invoice",
                "quotation",
                "product",
                "service",
                "part",
                "customer_asset",
                "asset",
                "technician",
                "project",
                "site",
                "supplier",
                "leave",
            )
        ):
            return "crud"
        return "other"

    @staticmethod
    def extract_module_label(nodeid: str) -> str:
        """Extracts a human-friendly module label from a pytest nodeid."""
        low = (nodeid or "").replace("\\", "/").lower()
        for mod, label in [
            ("customer_asset", "Customer Assets"),
            ("customer_export", "Customer Export"),
            ("quotation_export", "Quotation Export"),
            ("invoice_export", "Invoice Export"),
            ("payment_export", "Payment Export"),
            ("infotech", "Info-Tech Sync"),
            ("customer", "Customers"),
            ("invoice", "Invoices"),
            ("quotation", "Quotations"),
            ("product", "Products"),
            ("service", "Services"),
            ("part", "Spare Parts"),
            ("asset", "Company Assets"),
            ("technician", "Technicians"),
            ("project", "Projects"),
            ("site", "Sites"),
            ("supplier", "Suppliers"),
            ("leave", "Leaves"),
        ]:
            if mod in low:
                return label
        return "Browser UI"

    def load_manifest(self) -> Dict[str, Any]:
        """Loads persisted video entries from video_manifest.json."""
        if self.manifest_path.exists():
            try:
                data = json.loads(self.manifest_path.read_text(encoding="utf-8"))
                if isinstance(data, dict) and isinstance(data.get("videos"), dict):
                    return data
            except Exception:
                pass
        return {"updated_at": "", "videos": {}}

    def record_entry(
        self,
        nodeid: str,
        test_name: str,
        video_rel_path: str,
        status: str,
        duration_sec: float,
        size_bytes: int,
    ) -> None:
        """Upserts a test video record keyed by pytest nodeid."""
        data = self.load_manifest()
        data["updated_at"] = time.strftime("%Y-%m-%d %H:%M:%S")
        data["videos"][nodeid] = {
            "nodeid": nodeid,
            "test_name": test_name,
            "suite": self.classify_suite(nodeid),
            "module": self.extract_module_label(nodeid),
            "status": status.upper(),
            "duration_sec": round(duration_sec, 2),
            "size_kb": round(size_bytes / 1024.0, 1),
            "video_path": video_rel_path.replace("\\", "/"),
            "recorded_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        self.manifest_path.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def get_summary_counts(self) -> Dict[str, int]:
        """Returns aggregate video counts for Master Enterprise Reporter badges."""
        entries = list(self.load_manifest().get("videos", {}).values())
        valid = [e for e in entries if (self.reports_dir / e.get("video_path", "")).exists()]
        return {
            "total": len(valid),
            "passed": sum(1 for e in valid if e.get("status") == "PASSED"),
            "failed": sum(1 for e in valid if e.get("status") == "FAILED"),
            "crud": sum(1 for e in valid if e.get("suite") == "crud"),
            "exports": sum(1 for e in valid if e.get("suite") == "exports"),
            "infotech": sum(1 for e in valid if e.get("suite") == "infotech"),
        }

    def generate_video_report(self, filename: str = "video_proof_report.html") -> Path:
        """Generates interactive Video Proof HTML gallery inside reports/."""
        manifest = self.load_manifest()
        raw_videos = list(manifest.get("videos", {}).values())

        # Keep only entries whose .webm file actually exists on disk
        videos: List[Dict[str, Any]] = [
            v for v in raw_videos if (self.reports_dir / v.get("video_path", "")).exists()
        ]
        # Order newest/most critical suites nicely (exports, infotech, crud) then module & test name
        videos.sort(key=lambda x: (x.get("suite", "z"), x.get("module", ""), x.get("test_name", "")))

        total_count = len(videos)
        passed_count = sum(1 for v in videos if v.get("status") == "PASSED")
        failed_count = sum(1 for v in videos if v.get("status") == "FAILED")
        crud_count = sum(1 for v in videos if v.get("suite") == "crud")
        export_count = sum(1 for v in videos if v.get("suite") == "exports")
        infotech_count = sum(1 for v in videos if v.get("suite") == "infotech")
        total_mb = sum(float(v.get("size_kb", 0.0)) for v in videos) / 1024.0
        updated_at = manifest.get("updated_at") or time.strftime("%Y-%m-%d %H:%M:%S")

        cards_html = ""
        for idx, v in enumerate(videos):
            suite = html.escape(v.get("suite", "other"), quote=True)
            mod = html.escape(v.get("module", "Browser UI"), quote=True)
            tname = html.escape(v.get("test_name", "test"), quote=True)
            nodeid = html.escape(v.get("nodeid", ""), quote=True)
            vpath = html.escape(v.get("video_path", ""), quote=True)
            status = v.get("status", "PASSED")
            badge_cls = "badge-pass" if status == "PASSED" else "badge-fail"
            dur = v.get("duration_sec", 0.0)
            size_kb = v.get("size_kb", 0.0)
            rec = html.escape(v.get("recorded_at", ""), quote=True)

            cards_html += f"""
            <div class="video-card" data-suite="{suite}" data-module="{mod.lower()}" data-search="{(tname + ' ' + mod + ' ' + nodeid).lower()}">
                <div class="card-top">
                    <div>
                        <span class="mod-pill">{mod}</span>
                        <span class="suite-pill">{suite.upper()}</span>
                    </div>
                    <span class="status-badge {badge_cls}">{status}</span>
                </div>
                <div class="card-title" title="{nodeid}">{tname}</div>
                <div class="video-frame">
                    <video controls preload="none" src="{vpath}"></video>
                </div>
                <div class="card-meta">
                    <span>Duration: <strong>{dur}s</strong> | Size: <strong>{size_kb:.0f} KB</strong></span>
                    <span>{rec}</span>
                </div>
                <div class="card-actions">
                    <button type="button" class="btn-watch" data-src="{vpath}" data-title="{mod} — {tname} ({status})" onclick="openVideoModal(this)">▶ Watch Fullscreen</button>
                    <a class="btn-dl" href="{vpath}" download="{Path(vpath).name}">⬇ Download .webm</a>
                </div>
            </div>
            """

        if not cards_html:
            cards_html = """
            <div style="grid-column: 1 / -1; background: #111827; border: 1px dashed #334155; border-radius: 12px; padding: 48px; text-align: center; color: #94a3b8;">
                <div style="font-size: 36px; margin-bottom: 12px;">🎬</div>
                <h3 style="color: #f8fafc; margin-bottom: 8px;">No Execution Videos Recorded Yet</h3>
                <p>Run any browser suite (<code>python run_all_crud.py</code>, <code>python run_all_exports.py</code>, or <code>python run_infotech_tests.py</code>) to capture real Playwright .webm proof videos automatically.</p>
            </div>
            """

        html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Happie FSM — Live Execution Video Proof Gallery</title>
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: #0b1120;
            color: #f8fafc;
            padding: 22px 26px 40px;
        }}
        .wrap {{ max-width: 1520px; margin: 0 auto; }}
        .header {{
            background: linear-gradient(135deg, #0f172a 0%, #172554 100%);
            border: 1px solid #1e293b;
            border-radius: 14px;
            padding: 20px 26px;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 16px;
            margin-bottom: 18px;
        }}
        .header h1 {{ font-size: 20px; color: #f8fafc; margin-bottom: 4px; }}
        .header p {{ font-size: 13px; color: #94a3b8; }}
        .stats-row {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
            gap: 14px;
            margin-bottom: 18px;
        }}
        .stat-box {{
            background: #111827;
            border: 1px solid #1e293b;
            border-radius: 10px;
            padding: 14px 18px;
        }}
        .stat-box .lbl {{ font-size: 11px; color: #94a3b8; text-transform: uppercase; letter-spacing: 0.5px; }}
        .stat-box .val {{ font-size: 24px; font-weight: 800; margin-top: 4px; color: #38bdf8; }}
        .controls {{
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            background: #111827;
            border: 1px solid #1e293b;
            border-radius: 10px;
            padding: 12px 16px;
            margin-bottom: 20px;
        }}
        .filter-group {{ display: flex; flex-wrap: wrap; gap: 8px; }}
        .filter-btn {{
            background: #1e293b;
            border: 1px solid #334155;
            color: #cbd5e1;
            padding: 7px 14px;
            border-radius: 8px;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.15s;
        }}
        .filter-btn:hover, .filter-btn.active {{
            background: #2563eb;
            border-color: #3b82f6;
            color: #ffffff;
        }}
        .search-input {{
            background: #0b1120;
            border: 1px solid #334155;
            color: #f8fafc;
            padding: 8px 14px;
            border-radius: 8px;
            font-size: 13px;
            min-width: 280px;
            outline: none;
        }}
        .search-input:focus {{ border-color: #3b82f6; }}
        .grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(370px, 1fr));
            gap: 18px;
        }}
        .video-card {{
            background: #111827;
            border: 1px solid #1e293b;
            border-radius: 12px;
            padding: 14px;
            display: flex;
            flex-direction: column;
            gap: 10px;
            transition: border-color 0.15s;
        }}
        .video-card:hover {{ border-color: #3b82f6; }}
        .card-top {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 8px;
        }}
        .mod-pill {{
            background: rgba(59, 130, 246, 0.18);
            color: #60a5fa;
            border: 1px solid rgba(59, 130, 246, 0.35);
            padding: 2px 8px;
            border-radius: 5px;
            font-size: 11px;
            font-weight: 700;
        }}
        .suite-pill {{
            background: rgba(148, 163, 184, 0.12);
            color: #94a3b8;
            padding: 2px 7px;
            border-radius: 5px;
            font-size: 10px;
            font-weight: 700;
            margin-left: 4px;
        }}
        .status-badge {{
            padding: 2px 9px;
            border-radius: 99px;
            font-size: 11px;
            font-weight: 800;
        }}
        .badge-pass {{ background: rgba(16, 185, 129, 0.18); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.35); }}
        .badge-fail {{ background: rgba(239, 68, 68, 0.18); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.35); }}
        .card-title {{
            font-size: 13px;
            font-weight: 600;
            color: #e2e8f0;
            word-break: break-word;
        }}
        .video-frame {{
            background: #020617;
            border: 1px solid #1e293b;
            border-radius: 8px;
            overflow: hidden;
            aspect-ratio: 16 / 9;
        }}
        .video-frame video {{
            width: 100%;
            height: 100%;
            display: block;
            object-fit: contain;
        }}
        .card-meta {{
            display: flex;
            justify-content: space-between;
            font-size: 11px;
            color: #94a3b8;
        }}
        .card-actions {{
            display: flex;
            gap: 8px;
        }}
        .btn-watch, .btn-dl {{
            flex: 1;
            text-align: center;
            padding: 7px 10px;
            border-radius: 7px;
            font-size: 12px;
            font-weight: 600;
            cursor: pointer;
            text-decoration: none;
        }}
        .btn-watch {{
            background: #2563eb;
            color: #ffffff;
            border: none;
        }}
        .btn-watch:hover {{ background: #1d4ed8; }}
        .btn-dl {{
            background: #1e293b;
            color: #e2e8f0;
            border: 1px solid #334155;
        }}
        .btn-dl:hover {{ background: #334155; }}
        .video-modal {{
            display: none;
            position: fixed;
            inset: 0;
            z-index: 999999;
            background: rgba(2, 6, 23, 0.94);
            backdrop-filter: blur(8px);
            align-items: center;
            justify-content: center;
            flex-direction: column;
            padding: 20px;
        }}
        .video-modal-title {{
            color: #f8fafc;
            font-size: 16px;
            font-weight: 700;
            margin-bottom: 12px;
        }}
        .video-modal video {{
            max-width: 94%;
            max-height: 84vh;
            border-radius: 10px;
            border: 1px solid #475569;
            background: #000;
        }}
        .video-modal-close {{
            position: absolute;
            top: 16px;
            right: 28px;
            font-size: 36px;
            color: #f8fafc;
            cursor: pointer;
            line-height: 1;
        }}
        .video-modal-close:hover {{ color: #38bdf8; }}
    </style>
</head>
<body>
    <div class="wrap">
        <div class="header">
            <div>
                <h1>🎬 Happie FSM — Live Playwright Video Execution Proof</h1>
                <p>Actual Chromium browser screen recordings (.webm @ 1280×720) captured automatically per test | Last Updated: {html.escape(updated_at)}</p>
            </div>
            <div class="status-badge badge-pass" style="font-size: 12px; padding: 6px 14px;">{total_count} Videos Recorded</div>
        </div>

        <div class="stats-row">
            <div class="stat-box"><div class="lbl">Total Recorded Videos</div><div class="val">{total_count}</div></div>
            <div class="stat-box"><div class="lbl">Passed Test Videos</div><div class="val" style="color: #34d399;">{passed_count}</div></div>
            <div class="stat-box"><div class="lbl">CRUD / Export / Info-Tech</div><div class="val" style="font-size: 18px; color: #a78bfa;">{crud_count} / {export_count} / {infotech_count}</div></div>
            <div class="stat-box"><div class="lbl">Total Recording Footprint</div><div class="val" style="color: #fbbf24;">{total_mb:.1f} MB</div></div>
        </div>

        <div class="controls">
            <div class="filter-group" id="suiteFilters">
                <button type="button" class="filter-btn active" data-filter="all" onclick="setSuiteFilter('all', this)">All Videos ({total_count})</button>
                <button type="button" class="filter-btn" data-filter="crud" onclick="setSuiteFilter('crud', this)">CRUD Testing ({crud_count})</button>
                <button type="button" class="filter-btn" data-filter="exports" onclick="setSuiteFilter('exports', this)">Export Suites ({export_count})</button>
                <button type="button" class="filter-btn" data-filter="infotech" onclick="setSuiteFilter('infotech', this)">Info-Tech UI ({infotech_count})</button>
                <button type="button" class="filter-btn" data-filter="failed" onclick="setSuiteFilter('failed', this)">Failed ({failed_count})</button>
            </div>
            <input type="text" id="videoSearch" class="search-input" placeholder="Search module or test name..." oninput="applyFilters()" />
        </div>

        <div class="grid" id="videoGrid">
            {cards_html}
        </div>
    </div>

    <div id="videoModal" class="video-modal" onclick="if (event.target === this) closeVideoModal()">
        <span class="video-modal-close" onclick="closeVideoModal()">&times;</span>
        <div class="video-modal-title" id="videoModalTitle"></div>
        <video id="videoModalPlayer" controls autoplay></video>
    </div>

    <script>
        let activeSuite = 'all';

        function applyFilters() {{
            const q = (document.getElementById('videoSearch').value || '').trim().toLowerCase();
            document.querySelectorAll('.video-card').forEach(card => {{
                const suite = card.dataset.suite;
                const search = card.dataset.search || '';
                const isFail = card.querySelector('.badge-fail') !== null;
                let suiteOk = (activeSuite === 'all') || (activeSuite === 'failed' ? isFail : suite === activeSuite);
                let searchOk = !q || search.includes(q);
                card.style.display = (suiteOk && searchOk) ? 'flex' : 'none';
            }});
        }}

        function setSuiteFilter(suite, btn) {{
            activeSuite = suite || 'all';
            document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
            if (btn) btn.classList.add('active');
            applyFilters();
        }}

        function selectFromModel(modelId) {{
            const map = {{
                'all': 'all', 'vid_all': 'all',
                'crud': 'crud', 'vid_crud': 'crud',
                'exports': 'exports', 'vid_exports': 'exports',
                'infotech': 'infotech', 'vid_infotech': 'infotech',
                'failed': 'failed'
            }};
            const target = map[modelId] || 'all';
            const btn = document.querySelector(`.filter-btn[data-filter="${{target}}"]`);
            setSuiteFilter(target, btn);
        }}

        function openVideoModal(btn) {{
            const src = btn.dataset.src;
            const title = btn.dataset.title || 'Test Execution Video';
            const player = document.getElementById('videoModalPlayer');
            document.getElementById('videoModalTitle').textContent = title;
            player.src = src;
            document.getElementById('videoModal').style.display = 'flex';
            player.play().catch(() => {{}});
        }}

        function closeVideoModal() {{
            const player = document.getElementById('videoModalPlayer');
            player.pause();
            player.src = '';
            document.getElementById('videoModal').style.display = 'none';
        }}

        document.addEventListener('keydown', e => {{
            if (e.key === 'Escape') closeVideoModal();
        }});

        window.addEventListener('message', event => {{
            if (event.data && event.data.type === 'SELECT_MODEL') {{
                selectFromModel(event.data.model);
            }}
        }});

        window.addEventListener('DOMContentLoaded', () => {{
            const params = new URLSearchParams(window.location.search);
            const m = params.get('m') || (window.location.hash || '').replace('#', '');
            if (m) selectFromModel(m);
        }});
    </script>
</body>
</html>
"""
        out_path = self.reports_dir / filename
        out_path.write_text(html_doc, encoding="utf-8")
        print(f"[VideoReporter] Generated Video Proof Report -> {out_path} ({total_count} videos)")
        return out_path
