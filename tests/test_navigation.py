import re

import pytest
from playwright.sync_api import Page, expect

from pages import DashboardPage, LoginPage


@pytest.mark.smoke
def test_logout_returns_to_login(dashboard: DashboardPage):
    dashboard.logout()

    login = LoginPage(dashboard.page)
    expect(dashboard.page).to_have_url(re.compile(r'/auth/login$'))
    expect(login.login_button).to_be_visible()


def test_protected_page_redirects_to_login_when_logged_out(page: Page):
    DashboardPage(page).open()

    expect(page).to_have_url(re.compile(r'/auth/login$'))


def test_dashboard_shows_widgets(dashboard: DashboardPage):
    expect(dashboard.widgets.first).to_be_visible()


@pytest.mark.parametrize(
    'menu_item, url_part',
    [
        ('Admin', '/admin/viewSystemUsers'),
        ('PIM', '/pim/viewEmployeeList'),
        ('Leave', '/leave/'),
        ('Time', '/time/'),
        ('My Info', '/pim/viewPersonalDetails'),
        ('Directory', '/directory/viewDirectory'),
    ],
)
def test_side_menu_navigation(dashboard: DashboardPage, menu_item, url_part):
    dashboard.go_to_menu(menu_item)

    expect(dashboard.page).to_have_url(re.compile(re.escape(url_part)))


def test_menu_search_filters_items(dashboard: DashboardPage):
    dashboard.search_menu('PIM')

    expect(dashboard.menu_items).to_have_count(1)
    expect(dashboard.menu_items.first).to_have_text('PIM')
