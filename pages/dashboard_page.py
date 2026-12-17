from playwright.sync_api import Page

from pages.base_page import BasePage


class DashboardPage(BasePage):
    PATH = '/dashboard/index'

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.widgets = page.locator('.orangehrm-dashboard-widget')
        self.menu_search = page.get_by_placeholder('Search')
        self.menu_items = page.locator('.oxd-main-menu-item')

    def search_menu(self, text: str) -> None:
        self.menu_search.fill(text)
