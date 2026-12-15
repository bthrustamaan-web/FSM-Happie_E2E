"""
Pytest Configuration & Shared Fixtures
======================================
Defines session-level and test-level fixtures for:
1. Playwright browser and context setup.
2. Automated login and session state caching.
3. Clean page creation per test function.
"""

import re
import time
import shutil
from pathlib import Path
import pytest
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page
from config.settings import settings, AUTH_STATE_PATH, INFOTECH_AUTH_STATE_PATH, REPORTS_DIR, VIDEOS_DIR
from pages.login_page import LoginPage
from pages.infotech_accounting_page import InfoTechAccountingPage
from services.video_reporter import VideoReporter


def _raw_video_dir() -> Path:
    d = VIDEOS_DIR / "_raw"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _finalize_test_video(page: Page, request, start_ts: float) -> None:
    """Closes page cleanly, saves finalized .webm under reports/videos/<suite>/, and updates manifest."""
    video = getattr(page, "video", None)
    raw_path = None
    if video:
        try:
            raw_path = Path(video.path())
        except Exception:
            raw_path = None

    try:
        if not page.is_closed():
            page.close()
    except Exception:
        pass

    if not raw_path or not raw_path.exists():
        return

    try:
        nodeid = request.node.nodeid
        test_name = request.node.name
        rep_call = getattr(request.node, "rep_call", None)
        status = "FAILED" if (rep_call and rep_call.failed) else "PASSED"
        duration_sec = max(0.1, time.time() - start_ts)

        reporter = VideoReporter(REPORTS_DIR)
        suite = reporter.classify_suite(nodeid)
        mod_slug = re.sub(r'[^a-z0-9]+', '_', reporter.extract_module_label(nodeid).lower()).strip('_') or "ui"
        safe_name = re.sub(r'[^A-Za-z0-9_.-]+', '_', test_name).strip('_')[:90] or "test"
        dest_dir = VIDEOS_DIR / suite
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest_path = dest_dir / f"{mod_slug}__{safe_name}.webm"
        shutil.move(str(raw_path), str(dest_path))

        reporter.record_entry(
            nodeid=nodeid,
            test_name=test_name,
            video_rel_path=str(dest_path.relative_to(REPORTS_DIR)),
            status=status,
            duration_sec=duration_sec,
            size_bytes=dest_path.stat().st_size,
        )
    except Exception as e:
        print(f"[Video Capture] Notice while saving video: {e}")

@pytest.fixture(scope="session")
def browser_instance():
    """
    Initializes a Chromium browser instance for the test session.
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=settings.HEADLESS)
        yield browser
        browser.close()

@pytest.fixture(scope="session")
def authenticated_context(browser_instance: Browser) -> BrowserContext:
    """
    Ensures an authenticated session is established and returns the context.
    Records Playwright execution videos (.webm @ 1280x720) per test page.
    """
    raw_dir = _raw_video_dir()
    ctx_kwargs = {
        "viewport": settings.BROWSER_VIEWPORT,
        "accept_downloads": True,
        "record_video_dir": str(raw_dir),
        "record_video_size": {"width": 1280, "height": 720},
    }
    if AUTH_STATE_PATH.exists():
        print(f"[Fixture] Loading existing auth state from: {AUTH_STATE_PATH}")
        ctx_kwargs["storage_state"] = str(AUTH_STATE_PATH)
    else:
        print("[Fixture] No existing auth state. Creating fresh context...")

    context = browser_instance.new_context(**ctx_kwargs)

    # Validate that we are actually logged in (discard setup page's blank login-check video)
    temp_page = context.new_page()
    login_page = LoginPage(temp_page)
    login_page.login_if_needed()
    temp_vid = getattr(temp_page, "video", None)
    temp_vid_path = Path(temp_vid.path()) if temp_vid else None
    temp_page.close()
    if temp_vid_path and temp_vid_path.exists():
        temp_vid_path.unlink(missing_ok=True)

    yield context
    context.close()
    try:
        VideoReporter(REPORTS_DIR).generate_video_report("video_proof_report.html")
    except Exception:
        pass


@pytest.fixture(scope="function")
def authed_page(authenticated_context: BrowserContext, request) -> Page:
    """
    Provides a freshly opened Page for an individual test, with active login credentials
    and automatic .webm video recording saved into reports/videos/.
    """
    start_ts = time.time()
    page = authenticated_context.new_page()
    request.node.page_instance = page
    yield page
    _finalize_test_video(page, request, start_ts)


@pytest.fixture(scope="session")
def infotech_authenticated_context(browser_instance: Browser) -> BrowserContext:
    """Ensures an authenticated context for Info-Tech Accounting with video recording."""
    ctx_kwargs = {
        "viewport": settings.BROWSER_VIEWPORT,
        "record_video_dir": str(_raw_video_dir()),
        "record_video_size": {"width": 1280, "height": 720},
    }
    if INFOTECH_AUTH_STATE_PATH.exists():
        ctx_kwargs["storage_state"] = str(INFOTECH_AUTH_STATE_PATH)
    context = browser_instance.new_context(**ctx_kwargs)
    yield context
    context.close()


@pytest.fixture(scope="function")
def infotech_accounting_page(infotech_authenticated_context: BrowserContext, request) -> InfoTechAccountingPage:
    """Provides a fresh Page for Info-Tech Accounting with active session and video recording."""
    start_ts = time.time()
    page = infotech_authenticated_context.new_page()
    request.node.infotech_page_instance = page
    acc_page = InfoTechAccountingPage(page)
    acc_page.ensure_authenticated()
    yield acc_page
    _finalize_test_video(page, request, start_ts)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Pytest hook that runs after each test phase (setup, call, teardown).
    Stores rep_call on the node and captures failure screenshots automatically.
    """
    outcome = yield
    report = outcome.get_result()
    if report.when == "call":
        item.rep_call = report

    if report.when == "call" and report.failed:
        # Retrieve page from item attributes or funcargs
        page = getattr(item, "page_instance", None) or getattr(item, "infotech_page_instance", None)
        if not page and hasattr(item, "funcargs"):
            candidate = item.funcargs.get("page") or item.funcargs.get("authed_page") or item.funcargs.get("infotech_page")
            if candidate:
                page = getattr(candidate, "page", candidate)

        if page and hasattr(page, "screenshot"):
            import re
            from config.settings import SCREENSHOTS_DIR
            try:
                if not page.is_closed():
                    # Clean filename of illegal Windows path characters
                    clean_name = re.sub(r'[/\\*?:"<>|\[\]\s]', '_', item.name)[:100]
                    fail_filename = f"failure_{clean_name}.png"
                    fail_path = SCREENSHOTS_DIR / fail_filename
                    fail_path.parent.mkdir(parents=True, exist_ok=True)

                    try:
                        page.screenshot(path=str(fail_path), timeout=6000, full_page=False)
                        print(f"\n[Pytest Hook] Failure detected! Screenshot saved -> {fail_path}")
                        extras = getattr(report, "extras", [])
                        try:
                            import pytest_html
                            extras.append(pytest_html.extras.image(str(fail_path)))
                            report.extras = extras
                        except Exception:
                            pass
                    except Exception as ss_err:
                        print(f"[Pytest Hook] Could not capture screenshot on failure: {ss_err}")
            except Exception as e:
                print(f"[Pytest Hook] Screenshot hook error: {e}")
