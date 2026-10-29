"""
Base Page Module
================
Provides foundational web automation utilities and wrappers around Playwright's Page object.
Every specific Page Object inherits from this BasePage class to ensure consistent error handling,
smart waits, and reliable UI interaction patterns.
"""

from pathlib import Path
from playwright.sync_api import Page, Locator, TimeoutError as PlaywrightTimeoutError
from config.settings import SCREENSHOTS_DIR, settings

class BasePage:
    """Base class for all Page Objects in the application."""

    def __init__(self, page: Page):
        """
        Initialize the base page with an active Playwright page instance.
        :param page: Active Playwright Page instance.
        """
        self.page = page

    def navigate_to(self, url: str, wait_until: str = "commit"):
        """
        Navigate to a specific URL. Defaults to 'commit' to avoid long polling network hangs,
        followed by a resilient wait for DOM content.
        :param url: Complete URL string to navigate to.
        :param wait_until: 'commit', 'domcontentloaded', 'load', or 'networkidle'.
        """
        print(f"[Nav] Navigating to: {url}")
        self.page.goto(url, wait_until="commit", timeout=settings.DEFAULT_TIMEOUT_MS)
        try:
            self.page.wait_for_load_state("domcontentloaded", timeout=12000)
        except Exception:
            pass

    def take_screenshot(self, name: str, full_page: bool = False) -> Path:
        """
        Capture a screenshot and save to the configured screenshots directory.
        Handles safe directory creation, filename sanitization, page availability,
        and graceful fallbacks.
        """
        import re
        try:
            if not self.page or self.page.is_closed():
                print(f"[Screenshot Warning] Cannot capture '{name}': Page is closed or not available.")
                return SCREENSHOTS_DIR / f"{name}.png"

            # Sanitize filename for legal Windows path characters
            sanitized_name = re.sub(r'[/\*?:"<>|]', '_', name)
            filename = f"{sanitized_name}.png" if not sanitized_name.endswith(".png") else sanitized_name
            save_path = SCREENSHOTS_DIR / filename
            save_path.parent.mkdir(parents=True, exist_ok=True)

            try:
                self.page.screenshot(path=str(save_path), timeout=8000, full_page=full_page)
            except Exception as e_full:
                if full_page:
                    self.page.screenshot(path=str(save_path), timeout=5000, full_page=False)
                else:
                    raise e_full

            print(f"[Screenshot] Saved -> {save_path}")
            return save_path
        except Exception as err:
            print(f"[Screenshot Error] Could not capture screenshot '{name}': {err}")
            return SCREENSHOTS_DIR / f"{name}.png"

    def safe_click(self, selector: str, timeout: int = 10000):
        """
        Safely wait for an element to be visible and clickable before clicking.
        :param selector: CSS or XPath selector string.
        :param timeout: Maximum wait time in milliseconds.
        """
        locator = self.page.locator(selector)
        locator.wait_for(state="visible", timeout=timeout)
        locator.click()

    def get_toast_message(self, timeout: int = 5000) -> str:
        """
        Check and capture any snackbar or toast notification text.
        :param timeout: Wait duration in milliseconds.
        :return: Captured toast message text or empty string.
        """
        try:
            toast = self.page.locator(".v-snack__content, .toast, .v-alert").first
            toast.wait_for(state="visible", timeout=timeout)
            text = toast.inner_text().strip()
            print(f"[Toast Notification] {text}")
            return text
        except PlaywrightTimeoutError:
            return ""

    def wait_for_seconds(self, seconds: float):
        """
        Pause execution for a given number of seconds (wrapper around wait_for_timeout).
        :param seconds: Number of seconds to wait.
        """
        self.page.wait_for_timeout(seconds * 1000)

