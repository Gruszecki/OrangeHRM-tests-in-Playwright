import re
import uuid

from playwright.sync_api import Page, expect

from pages import AddEmployeePage, EmployeeListPage


def test_add_employee(logged_in_page: Page):
    first_name = 'Test'
    last_name = f'Auto{uuid.uuid4().hex[:8]}'

    add_page = AddEmployeePage(logged_in_page)
    add_page.open()
    add_page.add_employee(first_name, last_name)

    expect(add_page.toast).to_contain_text('Successfully Saved')
    expect(logged_in_page).to_have_url(re.compile(r'/pim/viewPersonalDetails/empNumber/\d+'))
    expect(add_page.profile_name).to_have_text(f'{first_name} {last_name}')


def test_add_employee_requires_first_and_last_name(logged_in_page: Page):
    add_page = AddEmployeePage(logged_in_page)
    add_page.open()
    add_page.save_button.click()

    expect(add_page.required_messages).to_have_count(2)


def test_search_for_added_employee(logged_in_page: Page):
    first_name = 'Search'
    last_name = f'Auto{uuid.uuid4().hex[:8]}'
    add_page = AddEmployeePage(logged_in_page)
    add_page.open()
    add_page.add_employee(first_name, last_name)
    expect(logged_in_page).to_have_url(re.compile(r'/pim/viewPersonalDetails/empNumber/\d+'))
    expect(add_page.profile_name).to_have_text(f'{first_name} {last_name}')

    employees = EmployeeListPage(logged_in_page)
    employees.open()
    employees.search_by_name(f'{first_name} {last_name}')

    expect(employees.result_rows).to_have_count(1)
    expect(employees.result_rows.first).to_contain_text(last_name)
