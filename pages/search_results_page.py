import allure
from pages.base_page import BasePage
from utils.price_parser import parse_max_price


class SearchResultsPage(BasePage):
    """Page object for eBay search results page with price filtering and paging."""

    # Locators (XPath)
    MIN_PRICE_INPUT = "xpath=//input[@id='_udlo']"
    MAX_PRICE_INPUT = "xpath=//input[@id='_udhi']"
    PRICE_FILTER_SUBMIT = "xpath=//button[@aria-label='Submit price range']"

    # Item listing XPath selectors — scoped to #srp-river-results to avoid ads/sponsored
    RESULTS_CONTAINER = "xpath=//div[@id='srp-river-results']"
    ITEM_CARD = "xpath=//div[@id='srp-river-results']//ul//li[contains(@class, 's-card')]"
    ITEM_LINK = "xpath=.//a[contains(@class, 's-card__link')]"
    ITEM_PRICE = "xpath=.//span[contains(@class, 's-card__price')]"

    NEXT_PAGE_BUTTON = "xpath=//a[contains(@class, 'pagination__next')]"

    @allure.step("Apply price filter: max ${max_price}")
    def apply_price_filter(self, max_price: float, min_price: float = None):
        """Use eBay's built-in price filter to narrow results."""
        try:
            self.wait_for_element(self.MAX_PRICE_INPUT, timeout=5000)
        except Exception:
            allure.attach(
                "Price filter inputs not found on page",
                name="price_filter_warning",
                attachment_type=allure.attachment_type.TEXT,
            )
            return

        if min_price is not None:
            self.page.locator(self.MIN_PRICE_INPUT).fill(str(int(min_price)))

        self.page.locator(self.MAX_PRICE_INPUT).fill(str(int(max_price)))

        submit_btn = self.page.locator(self.PRICE_FILTER_SUBMIT)
        if submit_btn.count() > 0:
            submit_btn.click()
        else:
            self.page.locator(self.MAX_PRICE_INPUT).press("Enter")

        self.page.wait_for_load_state("load")
        self.take_screenshot("price_filter_applied")

    @allure.step("Collect up to {limit} items under ${max_price}")
    def get_items_under_price(self, max_price: float, limit: int = 5) -> list[str]:
        """Collect URLs of items whose price is at or below max_price.

        Uses XPath to locate items on the page. Supports pagination: if fewer
        than `limit` items found on the current page and a 'Next' button exists,
        moves to the next page to collect more.

        Returns:
            List of item URLs (up to `limit`).
        """
        collected_urls: list[str] = []

        while len(collected_urls) < limit:
            new_urls = self._collect_from_current_page(max_price, limit - len(collected_urls))
            collected_urls.extend(new_urls)

            if len(collected_urls) >= limit:
                break

            if not self._go_to_next_page():
                break

        return collected_urls[:limit]

    def _collect_from_current_page(self, max_price: float, needed: int) -> list[str]:
        """Parse the current results page and return URLs of items within budget.

        Uses XPath to find item cards, extract prices, and collect URLs
        of items whose first price is <= max_price.
        """
        urls: list[str] = []

        # Wait for item cards to load (XPath)
        self.page.wait_for_selector(self.ITEM_CARD, state="attached", timeout=15000)

        items = self.page.locator(self.ITEM_CARD).all()

        for item in items:
            if len(urls) >= needed:
                break

            try:
                # XPath relative to the current item card
                price_els = item.locator(self.ITEM_PRICE)
                if price_els.count() == 0:
                    continue

                # For range prices like "ILS 118 to ILS 124" eBay renders multiple
                # s-card__price spans. Combine them all and take the upper bound —
                # an item should only pass the budget filter if its *highest*
                # variant price fits the budget.
                price_text = " ".join(price_els.all_inner_texts())
                price = parse_max_price(price_text)

                if price is None:
                    continue

                if price <= max_price:
                    # XPath relative to card — find first link with href
                    link_el = item.locator(self.ITEM_LINK)
                    if link_el.count() > 0:
                        href = link_el.first.get_attribute("href")
                        # Validate URL: must be a real eBay item page
                        if href and "ebay.com/itm/" in href:
                            urls.append(href)
            except Exception:
                continue

        return urls

    def _go_to_next_page(self) -> bool:
        """Click the 'Next' pagination button if it exists.

        Returns True if navigation was successful, False otherwise.
        """
        next_btn = self.page.locator(self.NEXT_PAGE_BUTTON)
        if next_btn.count() > 0 and next_btn.is_visible():
            with allure.step("Navigate to next search results page"):
                next_btn.click()
                self.page.wait_for_load_state("load")
                return True
        return False

    def has_next_page(self) -> bool:
        """Check if a 'Next' page button is available."""
        return self.page.locator(self.NEXT_PAGE_BUTTON).count() > 0
