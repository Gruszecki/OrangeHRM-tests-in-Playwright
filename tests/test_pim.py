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


def test_reset_clears_employee_information_filters(logged_in_page: Page):
    employees = EmployeeListPage(logged_in_page)
    employees.open()
    employees.wait_for_list()

    # Use an id no employee has, so the search returns nothing and the reset visibly restores the list.
    employees.employee_name_input.fill('No Such Employee')
    employees.employee_id_input.fill(f'X{uuid.uuid4().hex[:8]}')
    employees.select_option(employees.employment_status_select, 'Full-Time Permanent')
    employees.select_option(employees.include_select, 'Current and Past Employees')
    supervisor = employees.select_autocomplete(employees.supervisor_name_input, 'a')
    employees.select_option(employees.job_title_select, 1)
    employees.select_option(employees.sub_unit_select, 1)
    employees.search()
    expect(employees.result_rows).to_have_count(0)
    expect(employees.supervisor_name_input).to_have_value(supervisor)
    expect(employees.job_title_select).not_to_have_text('-- Select --')
    expect(employees.sub_unit_select).not_to_have_text('-- Select --')

    employees.reset()

    expect(employees.employee_name_input).to_have_value('')
    expect(employees.employee_id_input).to_have_value('')
    expect(employees.employment_status_select).to_have_text('-- Select --')
    expect(employees.include_select).to_have_text('Current Employees Only')
    expect(employees.supervisor_name_input).to_have_value('')
    expect(employees.job_title_select).to_have_text('-- Select --')
    expect(employees.sub_unit_select).to_have_text('-- Select --')
    expect(employees.result_rows.first).to_be_visible()
