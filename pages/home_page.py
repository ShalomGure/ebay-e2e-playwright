import allure
from pages.base_page import BasePage


class HomePage(BasePage):
    """Page object for eBay home page."""

    URL = "https://www.ebay.com"

    # Locators (XPath)
    SEARCH_INPUT = "xpath=//input[@id='gh-ac']"
    SEARCH_BUTTON = "xpath=//button[@id='gh-search-btn']"

    @allure.step("Open eBay homepage")
    def open(self):
        """Navigate to the eBay homepage."""
        self.navigate(self.URL)
        self.wait_for_element(self.SEARCH_INPUT)

    @allure.step("Search for: {query}")
    def search(self, query: str):
        """Type a query into the search box and submit."""
        self.page.locator(self.SEARCH_INPUT).fill(query)
        self.page.locator(self.SEARCH_BUTTON).click()
        self.page.wait_for_load_state("load")
