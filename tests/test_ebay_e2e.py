import logging
import allure
import pytest
from playwright.sync_api import Page

from pages.home_page import HomePage
from pages.login_page import LoginPage
from pages.search_results_page import SearchResultsPage
from pages.product_page import ProductPage
from pages.cart_page import CartPage
from utils.config_loader import ConfigLoader

logger = logging.getLogger(__name__)


@allure.step("Search items by name under price: query={query}, maxPrice={max_price}, limit={limit}")
def search_items_by_name_under_price(
    page: Page, query: str, max_price: float, limit: int = 5
) -> list[str]:
    """Search eBay for items matching `query` with price <= max_price.

    Uses eBay's price filter when available, then collects up to `limit`
    item URLs from the results (with pagination support).

    Returns:
        List of product URLs (up to `limit`).
    """
    home = HomePage(page)
    home.open()
    home.search(query)

    results = SearchResultsPage(page)
    results.apply_price_filter(max_price=max_price)
    urls = results.get_items_under_price(max_price=max_price, limit=limit)

    logger.info(f"Found {len(urls)} items for '{query}' under ${max_price}")
    allure.attach(
        "\n".join(urls) if urls else "No items found",
        name="collected_urls",
        attachment_type=allure.attachment_type.TEXT,
    )
    return urls


@allure.step("Add items to cart")
def add_items_to_cart(page: Page, urls: list[str]):
    """Open each product URL, select random variants, and add to cart.

    Each iteration opens the product URL with an absolute navigation, so no
    intermediate "back" navigation is needed between items.

    Args:
        page: Playwright page instance.
        urls: List of product page URLs to add.
    """
    count = len(urls)
    for i, url in enumerate(urls, 1):
        with allure.step(f"Adding item {i}/{count}: {url}"):
            product = ProductPage(page)
            product.open(url)

            # Skip 404 / invalid pages
            if not product.is_page_valid():
                product.take_screenshot(f"item_{i}_page_not_found")
                logger.warning(f"Item {i}/{count} page not found, skipping: {url}")
                continue

            product.select_random_variants()

            if product.is_add_to_cart_available():
                product.add_to_cart()
                product.take_screenshot(f"item_{i}_added_to_cart")
                logger.info(f"Item {i}/{count} added to cart: {url}")
            else:
                product.take_screenshot(f"item_{i}_no_cart_button")
                logger.warning(f"Item {i}/{count} has no 'Add to cart' button: {url}")


@allure.step("Assert cart total does not exceed ${budget_per_item} x {items_count}")
def assert_cart_total_not_exceeds(
    page: Page, budget_per_item: float, items_count: int
):
    """Open the cart and verify the total is within budget.

    Args:
        page: Playwright page instance.
        budget_per_item: Max allowed price per item.
        items_count: Number of items expected in cart.
    """
    cart = CartPage(page)
    cart.open()
    cart.assert_total_not_exceeds(budget_per_item, items_count)


@allure.feature("eBay Shopping")
@allure.story("Full E2E: Search, Add to Cart, Verify Total")
class TestEbayE2E:
    """End-to-end test for eBay: search, filter by price, add to cart, verify total."""

    @allure.title("Complete shopping flow with price budget verification")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_full_shopping_flow(self, page: Page, config: ConfigLoader):
        """Execute the full eBay shopping scenario:
        1. Login
        2. Search for items under a price limit
        3. Add found items to cart
        4. Verify cart total does not exceed the budget
        """
        query = config.search_query
        max_price = config.max_price
        limit = config.item_limit

        # Step 1 — Login
        with allure.step("Step 1: Login to eBay"):
            if config.ebay_username and config.ebay_password:
                login_page = LoginPage(page)
                login_page.login(config.ebay_username, config.ebay_password)
            else:
                logger.info("No credentials provided — proceeding as guest")
                allure.attach(
                    "No credentials in .env — running as guest",
                    name="login_skipped",
                    attachment_type=allure.attachment_type.TEXT,
                )

        # Step 2 — Search items under price
        with allure.step(f"Step 2: Search '{query}' under ${max_price}"):
            urls = search_items_by_name_under_price(page, query, max_price, limit)
            assert len(urls) > 0, (
                f"No items found for '{query}' under ${max_price}"
            )
            logger.info(f"Collected {len(urls)} item URLs")

        # Step 3 — Add items to cart
        with allure.step("Step 3: Add items to cart"):
            add_items_to_cart(page, urls)

        # Step 4 — Verify cart total
        with allure.step("Step 4: Verify cart total within budget"):
            assert_cart_total_not_exceeds(page, max_price, len(urls))
