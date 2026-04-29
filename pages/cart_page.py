import logging
import allure
from pages.base_page import BasePage
from utils.price_parser import parse_price

logger = logging.getLogger(__name__)


class CartPage(BasePage):
    """Page object for eBay shopping cart page."""

    URL = "https://cart.ebay.com"

    # Locators (XPath)
    SUBTOTAL = "xpath=//div[@data-test-id='SUBTOTAL']//span[contains(@class, 'text-display-span')]"
    SUBTOTAL_FALLBACK = "xpath=//*[contains(text(), 'Subtotal')]"
    CART_ITEMS = "xpath=//div[@data-test-id='cart-item']"
    CAPTCHA_INDICATOR = "xpath=//div[contains(@class, 'captcha')]"

    @allure.step("Open shopping cart")
    def open(self):
        """Navigate to the cart page."""
        self.navigate(self.URL)

        # Wait for cart contents (subtotal) or a CAPTCHA challenge to appear
        cart_or_captcha = self.page.locator(self.SUBTOTAL).or_(
            self.page.locator(self.CAPTCHA_INDICATOR)
        )
        try:
            cart_or_captcha.first.wait_for(state="visible", timeout=10000)
        except Exception:
            pass

        # Detect CAPTCHA redirect
        if "captcha" in self.page.url.lower():
            self.take_screenshot("cart_captcha_blocked")
            logger.warning("CAPTCHA detected on cart page — eBay is blocking automated access")
            allure.attach(
                f"CAPTCHA detected at: {self.page.url}\n"
                "eBay blocks automated cart access. "
                "Per assignment instructions, CAPTCHA handling is not required.",
                name="captcha_warning",
                attachment_type=allure.attachment_type.TEXT,
            )

    def _is_captcha_page(self) -> bool:
        """Check if the current page is a CAPTCHA challenge."""
        return "captcha" in self.page.url.lower()

    @allure.step("Get cart total amount")
    def get_cart_total(self) -> float:
        """Read the subtotal/total amount from the cart page.

        Returns:
            The cart total as a float.

        Raises:
            Exception: If CAPTCHA blocks access or total cannot be read.
        """
        if self._is_captcha_page():
            raise Exception(
                "CAPTCHA is blocking access to cart page. "
                "Per assignment instructions, CAPTCHA handling is not required."
            )

        # Try primary XPath selector
        subtotal_el = self.page.locator(self.SUBTOTAL)
        if subtotal_el.count() > 0:
            text = subtotal_el.first.inner_text()
            price = parse_price(text)
            if price is not None:
                return price

        # Fallback: look for any element with subtotal text and a price nearby
        all_text = self.page.inner_text("body")
        for line in all_text.split("\n"):
            if "subtotal" in line.lower() or "sub-total" in line.lower():
                price = parse_price(line)
                if price is not None:
                    return price

        raise Exception("Could not read cart total from page")

    @allure.step("Assert cart total does not exceed ${budget_per_item} x {items_count}")
    def assert_total_not_exceeds(self, budget_per_item: float, items_count: int):
        """Verify the cart total is within the allowed budget.

        Args:
            budget_per_item: Maximum price per item.
            items_count: Number of items in cart.
        """
        total = self.get_cart_total()
        max_allowed = budget_per_item * items_count

        self.take_screenshot("cart_total_verification")

        allure.attach(
            f"Cart total: ${total:.2f}\n"
            f"Max allowed: ${max_allowed:.2f} (${budget_per_item} x {items_count})\n"
            f"Within budget: {total <= max_allowed}",
            name="cart_total_check",
            attachment_type=allure.attachment_type.TEXT,
        )

        assert total <= max_allowed, (
            f"Cart total ${total:.2f} exceeds budget "
            f"${max_allowed:.2f} (${budget_per_item} x {items_count})"
        )

    def get_item_count(self) -> int:
        """Return the number of items visible in the cart."""
        return self.page.locator(self.CART_ITEMS).count()
