"""
Pytest Configuration & Shared Fixtures
======================================
Defines session-level and test-level fixtures for:
1. Playwright browser and context setup.
2. Automated login and session state caching.
3. Clean page creation per test function.
"""

import pytest
from playwright.sync_api import sync_playwright, Browser, BrowserContext, Page
from config.settings import settings, AUTH_STATE_PATH, INFOTECH_AUTH_STATE_PATH
from pages.login_page import LoginPage
from pages.infotech_accounting_page import InfoTechAccountingPage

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
    If auth_state.json exists and is valid, loads it; otherwise performs login.
    """
    if AUTH_STATE_PATH.exists():
        print(f"[Fixture] Loading existing auth state from: {AUTH_STATE_PATH}")
        context = browser_instance.new_context(
            storage_state=str(AUTH_STATE_PATH),
            viewport=settings.BROWSER_VIEWPORT,
            accept_downloads=True
        )
    else:
        print("[Fixture] No existing auth state. Creating fresh context...")
        context = browser_instance.new_context(
            viewport=settings.BROWSER_VIEWPORT,
            accept_downloads=True
        )

    # Validate that we are actually logged in
    temp_page = context.new_page()
    login_page = LoginPage(temp_page)
    login_page.login_if_needed()
    temp_page.close()

    yield context
    context.close()

@pytest.fixture(scope="function")
def authed_page(authenticated_context: BrowserContext, request) -> Page:
    """
    Provides a freshly opened Page for an individual test, with active login credentials.
    Attaches page instance to the test node for automatic failure screenshot capture.
    """
    page = authenticated_context.new_page()
    request.node.page_instance = page
    yield page
    page.close()

@pytest.fixture(scope="session")
def infotech_authenticated_context(browser_instance: Browser) -> BrowserContext:
    """Ensures an authenticated context for Info-Tech Accounting."""
    if INFOTECH_AUTH_STATE_PATH.exists():
        context = browser_instance.new_context(
            storage_state=str(INFOTECH_AUTH_STATE_PATH),
            viewport=settings.BROWSER_VIEWPORT
        )
    else:
        context = browser_instance.new_context(
            viewport=settings.BROWSER_VIEWPORT
        )
    yield context
    context.close()


@pytest.fixture(scope="function")
def infotech_accounting_page(infotech_authenticated_context: BrowserContext, request) -> InfoTechAccountingPage:
    """Provides a fresh Page for Info-Tech Accounting with active session."""
    page = infotech_authenticated_context.new_page()
    request.node.infotech_page_instance = page
    acc_page = InfoTechAccountingPage(page)
    acc_page.ensure_authenticated()
    yield acc_page
    page.close()


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """
    Pytest hook that runs after each test phase (setup, call, teardown).
    If a test fails during the 'call' phase, it automatically captures a screenshot
    and embeds it into pytest-html report.
    """
    outcome = yield
    report = outcome.get_result()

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
