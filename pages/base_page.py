import os
import allure
from playwright.sync_api import Page


class BasePage:
    """Base class for all page objects. Provides shared utilities."""

    def __init__(self, page: Page):
        self.page = page
        self._screenshots_dir = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "screenshots"
        )

    def navigate(self, url: str):
        """Navigate to a URL and wait for the page to load."""
        self.page.goto(url, wait_until="domcontentloaded", timeout=30000)
        try:
            self.page.wait_for_load_state("networkidle", timeout=10000)
        except Exception:
            # Some pages (like eBay homepage) never reach networkidle due to
            # continuous background requests — domcontentloaded is sufficient
            pass

    def take_screenshot(self, name: str) -> str:
        """Take a screenshot and attach it to the Allure report.

        Returns the file path of the screenshot.
        """
        path = os.path.join(self._screenshots_dir, f"{name}.png")
        self.page.screenshot(path=path)
        allure.attach.file(path, name=name, attachment_type=allure.attachment_type.PNG)
        return path

    def wait_for_element(self, selector: str, timeout: int = 10000):
        """Wait for an element to be visible on the page."""
        self.page.wait_for_selector(selector, state="visible", timeout=timeout)
