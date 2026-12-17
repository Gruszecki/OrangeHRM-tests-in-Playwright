from playwright.sync_api import Page

from pages.base_page import BasePage


class EmployeeListPage(BasePage):
    PATH = '/pim/viewEmployeeList'

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.add_button = page.get_by_role('button', name='Add')
        self.employee_name_input = page.get_by_placeholder('Type for hints...').first
        self.search_button = page.get_by_role('button', name='Search')
        self.result_rows = page.locator('.oxd-table-card')
        self.records_found = page.locator('.orangehrm-horizontal-padding span.oxd-text')

    def search_by_name(self, name: str) -> None:
        # Let the initial (unfiltered) list finish loading, or it can overwrite the search results.
        self.result_rows.first.wait_for()
        self.employee_name_input.fill(name)
        with self.page.expect_response(
            lambda r: '/api/v2/pim/employees' in r.url and 'nameOrId' in r.url
        ):
            self.search_button.click()


class AddEmployeePage(BasePage):
    PATH = '/pim/addEmployee'

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.first_name_input = page.get_by_placeholder('First Name')
        self.middle_name_input = page.get_by_placeholder('Middle Name')
        self.last_name_input = page.get_by_placeholder('Last Name')
        self.save_button = page.get_by_role('button', name='Save')
        self.required_messages = page.locator('.oxd-input-field-error-message')
        self.profile_name = page.locator('.orangehrm-edit-employee-name h6')

    def add_employee(self, first_name: str, last_name: str, middle_name: str = '') -> None:
        self.first_name_input.fill(first_name)
        if middle_name:
            self.middle_name_input.fill(middle_name)
        self.last_name_input.fill(last_name)
        self.save_button.click()
