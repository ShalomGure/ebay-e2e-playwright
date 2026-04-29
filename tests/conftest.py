import sys
import os

# Ensure the project root is on sys.path so 'pages' and 'utils' are importable
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest
import allure
from playwright.sync_api import sync_playwright
from utils.config_loader import ConfigLoader


@pytest.fixture(scope="session")
def config():
    """Load test configuration once per session."""
    return ConfigLoader()


@pytest.fixture(scope="session")
def browser(config):
    """Launch a browser instance for the entire test session.

    Both `browser.close()` and `pw.stop()` run from `finally` blocks so the
    Playwright server process is reliably released even if launch fails or
    a test raises mid-session.
    """
    pw = sync_playwright().start()
    try:
        browser = pw.chromium.launch(
            headless=config.headless,
            slow_mo=config.slow_mo,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
            ],
        )
        try:
            yield browser
        finally:
            browser.close()
    finally:
        pw.stop()


@pytest.fixture
def page(browser):
    """Create a new browser context and page for each test.

    Cleanup runs from `finally` blocks so the context is always released
    even if the test raises — otherwise contexts pile up across the session.
    """
    context = browser.new_context(
        viewport={"width": 1920, "height": 1080},
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/136.0.0.0 Safari/537.36"
        ),
        locale="en-US",
    )
    try:
        pg = context.new_page()
        try:
            yield pg
        finally:
            pg.close()
    finally:
        context.close()
