import random
import logging
import allure
from pages.base_page import BasePage

logger = logging.getLogger(__name__)


class ProductPage(BasePage):
    """Page object for an eBay product detail page."""

    # Locators (XPath)
    ADD_TO_CART_BUTTON = "xpath=//a[contains(@id, 'atcBtn')]"
    ADD_TO_CART_FALLBACK = "xpath=//a[.//span[text()='Add to cart']]"

    # Variant selectors (XPath) — eBay uses custom listbox components
    # Each variant (Size, Color) is inside a div.x-sku
    VARIANT_CONTAINER = "xpath=//div[contains(@class, 'x-sku')]"
    VARIANT_BUTTON = "xpath=.//button[contains(@class, 'listbox-button__control')]"
    VARIANT_OPTIONS = "xpath=.//div[@role='option' and @data-sku-value-name]"

    MAIN_CONTENT = "xpath=//div[@id='mainContent']"
    PAGE_NOT_FOUND = "xpath=//h1[contains(text(), 'looked everywhere')]"

    @allure.step("Open product page: {url}")
    def open(self, url: str):
        """Navigate to a product page."""
        self.navigate(url)
        try:
            self.page.wait_for_selector(self.MAIN_CONTENT, state="visible", timeout=15000)
        except Exception:
            pass

    def is_page_valid(self) -> bool:
        """Check if the page loaded successfully (not a 404)."""
        if self.page.locator(self.PAGE_NOT_FOUND).count() > 0:
            logger.warning(f"404 page detected: {self.page.url}")
            return False
        if self.page.locator(self.MAIN_CONTENT).count() == 0:
            logger.warning(f"Main content not found: {self.page.url}")
            return False
        return True

    @allure.step("Select random variants (size/color) if available")
    def select_random_variants(self):
        """Detect and select random variants (size, color, etc.) from available options.

        eBay uses a custom listbox component (not native <select>).
        Each variant group is a div.x-sku containing:
        - A button that opens the dropdown
        - div[role='option'] elements with data-sku-value-name attributes
        """
        variant_groups = self.page.locator(self.VARIANT_CONTAINER).all()

        if not variant_groups:
            logger.info("No variant selectors found on this product page")
            return

        logger.info(f"Found {len(variant_groups)} variant group(s)")

        for i, group in enumerate(variant_groups):
            try:
                # Click the dropdown button to open the listbox
                btn = group.locator(self.VARIANT_BUTTON)
                if btn.count() == 0:
                    continue

                label = btn.locator("xpath=.//span[@class='btn__label']").inner_text()
                logger.info(f"Opening variant dropdown: {label}")
                btn.click()

                # Wait for the listbox to expand — first option becomes visible
                try:
                    group.locator(self.VARIANT_OPTIONS).first.wait_for(
                        state="visible", timeout=5000
                    )
                except Exception:
                    logger.warning(f"Variant dropdown {label} did not open in time")
                    continue

                # Find all valid options (with data-sku-value-name, excluding "Select")
                options = group.locator(self.VARIANT_OPTIONS).all()

                if not options:
                    logger.warning(f"No options found for variant {label}")
                    continue

                # Pick a random option and click it
                chosen = random.choice(options)
                chosen_name = chosen.get_attribute("data-sku-value-name")
                chosen.click()
                logger.info(f"Selected {label} '{chosen_name}'")

                # Selection accepted when the listbox closes (option no longer visible)
                try:
                    chosen.wait_for(state="hidden", timeout=5000)
                except Exception:
                    pass

            except Exception as e:
                logger.warning(f"Could not select variant {i+1}: {e}")
                continue

    @allure.step("Add item to cart")
    def add_to_cart(self):
        """Click the 'Add to cart' button."""
        add_btn = self.page.locator(self.ADD_TO_CART_BUTTON)
        if add_btn.count() > 0 and add_btn.is_visible():
            add_btn.click()
        else:
            fallback = self.page.locator(self.ADD_TO_CART_FALLBACK)
            if fallback.count() > 0 and fallback.is_visible():
                fallback.click()
            else:
                raise Exception("Add to cart button not found on page")

        # eBay typically redirects to /cart after add — wait for that as the success signal.
        # Some flows show an in-page confirmation instead; fall back to load state.
        try:
            self.page.wait_for_url("**cart**", timeout=10000)
        except Exception:
            self.page.wait_for_load_state("load", timeout=5000)

    def is_add_to_cart_available(self, timeout: int = 5000) -> bool:
        """Return True once the Add to Cart button becomes visible within `timeout` ms."""
        btn = self.page.locator(self.ADD_TO_CART_BUTTON).or_(
            self.page.locator(self.ADD_TO_CART_FALLBACK)
        )
        try:
            btn.first.wait_for(state="visible", timeout=timeout)
            return True
        except Exception:
            return False
