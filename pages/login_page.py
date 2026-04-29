import allure
from pages.base_page import BasePage


class LoginPage(BasePage):
    """Page object for eBay sign-in page."""

    URL = "https://signin.ebay.com/ws/eBayISAPI.dll?SignIn"

    # Locators (XPath)
    USERNAME_INPUT = "xpath=//input[@id='userid']"
    PASSWORD_INPUT = "xpath=//input[@id='pass']"
    SIGN_IN_BUTTON = "xpath=//button[@id='sgnBt']"

    @allure.step("Login with username: {username}")
    def login(self, username: str, password: str):
        """Perform login with the given credentials."""
        self.navigate(self.URL)
        self.wait_for_element(self.USERNAME_INPUT)

        self.page.locator(self.USERNAME_INPUT).fill(username)
        self.page.locator(self.SIGN_IN_BUTTON).click()

        self.wait_for_element(self.PASSWORD_INPUT)
        self.page.locator(self.PASSWORD_INPUT).fill(password)
        self.page.locator(self.SIGN_IN_BUTTON).click()

        self.page.wait_for_load_state("load")
        self.take_screenshot("login_completed")
