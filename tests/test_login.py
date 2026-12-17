import re

import pytest
from playwright.sync_api import expect

from pages import DashboardPage, LoginPage


@pytest.mark.smoke
def test_login_with_valid_credentials(login_page: LoginPage, credentials: dict):
    login_page.login(credentials['username'], credentials['password'])

    dashboard = DashboardPage(login_page.page)
    expect(login_page.page).to_have_url(re.compile(r'/dashboard/index$'))
    expect(dashboard.header_title).to_have_text('Dashboard')


@pytest.mark.parametrize(
    'username, password',
    [
        ('Admin', 'wrong-password'),
        ('unknown-user', 'admin123'),
        ('unknown-user', 'wrong-password'),
    ],
)
def test_login_with_invalid_credentials_shows_error(login_page: LoginPage, username, password):
    login_page.login(username, password)

    expect(login_page.error_alert).to_have_text('Invalid credentials')
    expect(login_page.page).to_have_url(re.compile(r'/auth/login$'))


@pytest.mark.parametrize(
    'username, password, expected_required',
    [
        ('', '', 2),
        ('Admin', '', 1),
        ('', 'admin123', 1),
    ],
)
def test_login_with_empty_fields_shows_required(login_page: LoginPage, username, password, expected_required):
    login_page.login(username, password)

    expect(login_page.required_messages).to_have_count(expected_required)
    expect(login_page.required_messages.first).to_have_text('Required')


def test_password_field_is_masked(login_page: LoginPage):
    expect(login_page.password_input).to_have_attribute('type', 'password')


def test_forgot_password_link_opens_reset_page(login_page: LoginPage):
    login_page.forgot_password_link.click()

    expect(login_page.page).to_have_url(re.compile(r'/auth/requestPasswordResetCode$'))
