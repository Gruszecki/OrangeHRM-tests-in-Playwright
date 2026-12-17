import os

import pytest
from playwright.sync_api import Page, expect

from pages import DashboardPage, LoginPage

# Public demo credentials, shown on the login page itself. Override with env vars if needed.
USERNAME = os.getenv('ORANGEHRM_USER', 'Admin')
PASSWORD = os.getenv('ORANGEHRM_PASSWORD', 'admin123')

# The public demo site is often slow, so give assertions more time than the 5 s default.
expect.set_options(timeout=15_000)


@pytest.fixture
def credentials() -> dict:
    return {'username': USERNAME, 'password': PASSWORD}


@pytest.fixture
def login_page(page: Page) -> LoginPage:
    login = LoginPage(page)
    login.open()
    return login


@pytest.fixture
def logged_in_page(login_page: LoginPage, credentials: dict) -> Page:
    """A page already logged in as the admin user, sitting on the dashboard."""
    login_page.login(credentials['username'], credentials['password'])
    login_page.page.wait_for_url('**/dashboard/index')
    return login_page.page


@pytest.fixture
def dashboard(logged_in_page: Page) -> DashboardPage:
    return DashboardPage(logged_in_page)
