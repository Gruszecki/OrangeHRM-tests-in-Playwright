from playwright.sync_api import Page

from pages.base_page import BasePage


class LoginPage(BasePage):
    PATH = '/auth/login'

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.username_input = page.get_by_placeholder('Username')
        self.password_input = page.get_by_placeholder('Password')
        self.login_button = page.get_by_role('button', name='Login')
        self.error_alert = page.locator('.oxd-alert-content-text')
        self.required_messages = page.locator('.oxd-input-field-error-message')
        self.forgot_password_link = page.get_by_text('Forgot your password?')

    def login(self, username: str, password: str) -> None:
        self.username_input.fill(username)
        self.password_input.fill(password)
        self.login_button.click()
