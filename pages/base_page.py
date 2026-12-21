from playwright.sync_api import Locator, Page


class BasePage:
    """Shared behavior for every page: navigation and the common layout (top bar, side menu)."""

    PATH = '/'

    def __init__(self, page: Page) -> None:
        self.page = page
        self.header_title: Locator = page.locator('.oxd-topbar-header-breadcrumb h6').first
        self.user_dropdown: Locator = page.locator('.oxd-userdropdown-tab')
        self.logout_link: Locator = page.get_by_role('menuitem', name='Logout')
        self.toast: Locator = page.locator('.oxd-toast')

    def open(self) -> 'BasePage':
        self.page.goto(f'/web/index.php{self.PATH}')
        return self

    def go_to_menu(self, item: str) -> None:
        self.page.locator('.oxd-main-menu-item', has_text=item).click()

    def go_to_tab(self, tab: str) -> None:
        """Click a tab in the module's top navigation bar, e.g. PIM > Reports."""
        self.page.locator('.oxd-topbar-body-nav-tab', has_text=tab).click()

    def logout(self) -> None:
        self.user_dropdown.click()
        self.logout_link.click()
