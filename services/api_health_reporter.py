"""
API Health 200 Verification HTML Reporter
=========================================
Generates `reports/api_health_200_report.html` and `reports/api_health_results.json`
with TC-API test case IDs, assertions, category sub-tabs, HTTP 200 verification
badges, live latencies, and Master Cockpit postMessage/hash integration.
"""

import html
import json
import time
from pathlib import Path
from typing import List, Dict, Any


CATEGORY_SLUG_MAP = {
    "Auth & Users": "api_auth",
    "Settings & Config": "api_settings",
    "Customer & CRM": "api_customer",
    "Sales & Billing": "api_sales",
    "Catalog & Assets": "api_catalog",
    "Calendar & Visits": "api_calendar",
    "FSM Operations & Reports": "api_operations",
    "Info-Tech Integration": "api_infotech",
}


class ApiHealthReporter:
    """Builds the visual HTML dashboard & JSON summary for Happie FSM API HTTP 200 test cases."""

    def __init__(self, reports_dir: Path = Path("reports")):
        self.reports_dir = Path(reports_dir)
        self.reports_dir.mkdir(parents=True, exist_ok=True)

    def generate_report(self, results: List[Dict[str, Any]], filename: str = "api_health_200_report.html") -> Path:
        out = self.reports_dir / filename
        total = len(results)
        passed = sum(1 for r in results if r.get("status_code") == 200)
        failed = total - passed
        avg_ms = round(sum(r.get("latency_ms", 0) for r in results) / total, 1) if total else 0.0
        max_ms = round(max((r.get("latency_ms", 0) for r in results), default=0.0), 1)
        categories = list(dict.fromkeys(r.get("category", "General") for r in results))

        # Persist machine-readable summary for MasterEnterpriseReporter
        by_slug: Dict[str, Dict[str, int]] = {}
        for r in results:
            cat = str(r.get("category", ""))
            slug = CATEGORY_SLUG_MAP.get(cat, "api_other")
            entry = by_slug.setdefault(slug, {"total": 0, "passed": 0})
            entry["total"] += 1
            if r.get("status_code") == 200:
                entry["passed"] += 1
        summary_json = self.reports_dir / "api_health_results.json"
        summary_json.write_text(
            json.dumps({"total": total, "passed": passed, "failed": failed, "by_slug": by_slug}, indent=2),
            encoding="utf-8",
        )

        rows_html = []
        for idx, r in enumerate(results, 1):
            code = r.get("status_code", 0)
            ok = code == 200
            badge_cls = "badge-pass" if ok else "badge-fail"
            result_cls = "res-pass" if ok else "res-fail"
            cat = str(r.get("category", ""))
            slug = CATEGORY_SLUG_MAP.get(cat, "api_all")
            cat_esc = html.escape(cat)
            method = html.escape(str(r.get("method", "GET")))
            endpoint = html.escape(str(r.get("path", "")))
            name = html.escape(str(r.get("name", "")))
            tc_id = f"TC-API-{idx:03d}"
            assertion = f"Assert {method} endpoint returns HTTP 200 OK and valid payload"
            latency = r.get("latency_ms", 0)
            note = html.escape(str(r.get("note", "")))
            rows_html.append(
                f"<tr data-cat='{cat_esc}' data-slug='{slug}' data-status='{'pass' if ok else 'fail'}'>"
                f"<td class='mono tc-id'>{tc_id}</td>"
                f"<td><span class='cat-pill'>{cat_esc}</span></td>"
                f"<td><strong>{name}</strong><div class='muted'>{assertion}</div></td>"
                f"<td><span class='method-pill'>{method}</span> <span class='mono'>{endpoint}</span></td>"
                f"<td class='mono'>200 OK</td>"
                f"<td><span class='{badge_cls}'>{code} {'OK' if ok else 'ERR'}</span></td>"
                f"<td><span class='{result_cls}'>{'PASSED' if ok else 'FAILED'}</span></td>"
                f"<td class='mono'>{latency} ms</td>"
                f"<td class='muted'>{note}</td>"
                f"</tr>"
            )

        cat_buttons = "".join(
            f"<button class='filter-btn' data-slug='{CATEGORY_SLUG_MAP.get(c, 'api_all')}' "
            f"onclick=\"filterRows('{html.escape(c)}', this)\">{html.escape(c)} ({by_slug.get(CATEGORY_SLUG_MAP.get(c, ''), {}).get('total', 0)})</button>"
            for c in categories
        )

        doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Happie FSM — Full Application APIs HTTP 200 Test Cases Report</title>
<style>
  :root {{ --bg:#0b1120; --card:#111a2e; --border:#1f2d4d; --text:#e2e8f0; --muted:#94a3b8; --accent:#38bdf8; --green:#10b981; --red:#ef4444; }}
  * {{ box-sizing:border-box; margin:0; padding:0; font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif; }}
  body {{ background:var(--bg); color:var(--text); padding:24px; }}
  .header {{ display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; margin-bottom:20px; border-bottom:1px solid var(--border); padding-bottom:16px; }}
  .title {{ font-size:22px; font-weight:700; color:#fff; }}
  .subtitle {{ color:var(--muted); font-size:13px; margin-top:4px; }}
  .status-banner {{ background:rgba(16,185,129,0.15); border:1px solid rgba(16,185,129,0.4); color:#34d399; padding:8px 14px; border-radius:999px; font-weight:700; font-size:13px; }}
  .cards {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:12px; margin-bottom:18px; }}
  .card {{ background:var(--card); border:1px solid var(--border); border-radius:10px; padding:14px 16px; }}
  .card .lbl {{ color:var(--muted); font-size:12px; text-transform:uppercase; }}
  .card .val {{ font-size:24px; font-weight:700; margin-top:6px; }}
  .controls {{ display:flex; flex-wrap:wrap; gap:8px; margin-bottom:14px; align-items:center; }}
  .filter-btn {{ background:#17233c; color:var(--text); border:1px solid var(--border); border-radius:999px; padding:6px 12px; cursor:pointer; font-size:12px; }}
  .filter-btn.active {{ background:var(--accent); color:#07111f; font-weight:700; border-color:var(--accent); }}
  .search-box {{ margin-left:auto; background:#17233c; color:#fff; border:1px solid var(--border); border-radius:8px; padding:7px 12px; font-size:13px; min-width:240px; }}
  .table-wrap {{ background:var(--card); border:1px solid var(--border); border-radius:10px; overflow:auto; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th, td {{ padding:10px 12px; border-bottom:1px solid var(--border); text-align:left; vertical-align:top; }}
  th {{ background:#0f172a; color:var(--muted); font-weight:600; position:sticky; top:0; }}
  .mono {{ font-family:ui-monospace,Consolas,monospace; font-size:12px; }}
  .tc-id {{ color:#38bdf8; font-weight:700; white-space:nowrap; }}
  .muted {{ color:var(--muted); font-size:11.5px; margin-top:2px; }}
  .cat-pill {{ background:#1e293b; color:#cbd5e1; padding:3px 8px; border-radius:6px; font-size:11px; white-space:nowrap; display:inline-block; }}
  .method-pill {{ background:#1e3a5f; color:#7dd3fc; padding:2px 6px; border-radius:4px; font-size:11px; font-weight:700; margin-right:4px; }}
  .badge-pass {{ background:rgba(16,185,129,0.16); color:#34d399; border:1px solid rgba(16,185,129,0.4); padding:3px 8px; border-radius:999px; font-size:11px; font-weight:700; white-space:nowrap; }}
  .badge-fail {{ background:rgba(239,68,68,0.16); color:#f87171; border:1px solid rgba(239,68,68,0.4); padding:3px 8px; border-radius:999px; font-size:11px; font-weight:700; white-space:nowrap; }}
  .res-pass {{ color:#34d399; font-weight:700; font-size:12px; }}
  .res-fail {{ color:#f87171; font-weight:700; font-size:12px; }}
</style>
</head>
<body>
  <div class="header">
    <div>
      <div class="title">Happie FSM — Full System APIs HTTP 200 Test Cases Report</div>
      <div class="subtitle">Generated at {time.strftime("%Y-%m-%d %H:%M:%S")} | Suite: tests/api/test_all_apis_200.py ({total} Automated Test Cases)</div>
    </div>
    <div class="status-banner">{passed} / {total} PASSED ({round(passed / total * 100, 1) if total else 0}% HTTP 200 OK)</div>
  </div>
  <div class="cards">
    <div class="card"><div class="lbl">Total API Test Cases</div><div class="val">{total}</div></div>
    <div class="card"><div class="lbl">HTTP 200 Passed</div><div class="val" style="color:var(--green)">{passed}</div></div>
    <div class="card"><div class="lbl">Non-200 Failed</div><div class="val" style="color:{'var(--red)' if failed else 'var(--green)'}">{failed}</div></div>
    <div class="card"><div class="lbl">Avg Latency</div><div class="val" style="color:var(--accent)">{avg_ms} ms</div></div>
    <div class="card"><div class="lbl">Max Latency</div><div class="val">{max_ms} ms</div></div>
  </div>
  <div class="controls">
    <button class="filter-btn active" data-slug="api_all" onclick="filterRows('ALL', this)">All Test Cases ({total})</button>
    {cat_buttons}
    <input class="search-box" type="text" placeholder="Search TC-API, endpoint path, or module..." oninput="searchRows(this.value)">
  </div>
  <div class="table-wrap">
    <table id="apiTable">
      <thead>
        <tr>
          <th>Test Case ID</th>
          <th>Module</th>
          <th>Test Case &amp; Assertion</th>
          <th>Endpoint URL</th>
          <th>Expected</th>
          <th>Actual Code</th>
          <th>Result</th>
          <th>Latency</th>
          <th>Response Summary</th>
        </tr>
      </thead>
      <tbody>
        {''.join(rows_html)}
      </tbody>
    </table>
  </div>
<script>
  let activeCat = 'ALL';
  let activeSlug = '';
  let searchQ = '';
  function applyFilters() {{
    const rows = document.querySelectorAll('#apiTable tbody tr');
    rows.forEach(r => {{
      const catOk = (activeCat === 'ALL' && !activeSlug) || (activeSlug ? (activeSlug === 'api_all' || r.dataset.slug === activeSlug) : r.dataset.cat === activeCat);
      const txtOk = !searchQ || r.innerText.toLowerCase().includes(searchQ);
      r.style.display = (catOk && txtOk) ? '' : 'none';
    }});
  }}
  function filterRows(cat, btn) {{
    activeCat = cat;
    activeSlug = '';
    document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
    if (btn) btn.classList.add('active');
    applyFilters();
  }}
  function filterBySlug(slug) {{
    activeCat = 'ALL';
    activeSlug = slug || 'api_all';
    document.querySelectorAll('.filter-btn').forEach(b => {{
      b.classList.toggle('active', b.dataset.slug === activeSlug);
    }});
    applyFilters();
  }}
  function searchRows(val) {{
    searchQ = (val || '').toLowerCase();
    applyFilters();
  }}
  window.addEventListener('message', ev => {{
    if (ev.data && ev.data.type === 'SELECT_MODEL' && ev.data.model) {{
      if (ev.data.model.startsWith('api_')) filterBySlug(ev.data.model);
    }}
  }});
  (function initFromUrl() {{
    const m = new URLSearchParams(window.location.search).get('m') || (window.location.hash || '').replace('#', '');
    if (m && m.startsWith('api_')) filterBySlug(m);
  }})();
</script>
</body>
</html>
"""
        out.write_text(doc, encoding="utf-8")
        return out
