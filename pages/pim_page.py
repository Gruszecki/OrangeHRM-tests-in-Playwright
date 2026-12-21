from playwright.sync_api import Page

from pages.base_page import BasePage


class EmployeeListPage(BasePage):
    PATH = '/pim/viewEmployeeList'

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.add_button = page.get_by_role('button', name='Add')
        self.employee_name_input = page.get_by_placeholder('Type for hints...').first
        self.employee_id_input = self._field('Employee Id').locator('input')
        self.employment_status_select = self._field('Employment Status').locator('.oxd-select-text')
        self.supervisor_name_input = self._field('Supervisor Name').locator('input')
        self.job_title_select = self._field('Job Title').locator('.oxd-select-text')
        self.sub_unit_select = self._field('Sub Unit').locator('.oxd-select-text')
        self.include_select = self._field('Include').locator('.oxd-select-text')
        self.dropdown_options = page.get_by_role('option')
        self.autocomplete_options = page.locator('.oxd-autocomplete-option').filter(
            has_not_text='Searching'
        )
        self.search_button = page.get_by_role('button', name='Search')
        self.reset_button = page.get_by_role('button', name='Reset')
        self.result_rows = page.locator('.oxd-table-card')
        self.records_found = page.locator('.orangehrm-horizontal-padding span.oxd-text')

    def _field(self, label: str):
        # OrangeHRM labels are not linked to their inputs, so find the form group by its label text.
        return self.page.locator('.oxd-input-group', has_text=label)

    def wait_for_list(self) -> None:
        # Let the initial (unfiltered) list finish loading, or it can overwrite later results.
        self.result_rows.first.wait_for()

    def select_option(self, select, option: str | int) -> None:
        """Pick a dropdown option by its text, or by its index (0 is '-- Select --')."""
        select.click()
        if isinstance(option, int):
            self.dropdown_options.nth(option).click()
        else:
            self.dropdown_options.filter(has_text=option).first.click()

    def select_autocomplete(self, input_field, text: str) -> str:
        """Type into an autocomplete field, pick the first suggestion and return its text."""
        input_field.fill(text)
        suggestion = self.autocomplete_options.first
        name = suggestion.inner_text()
        suggestion.click()
        return name

    def search(self) -> None:
        with self.page.expect_response(lambda r: '/api/v2/pim/employees' in r.url):
            self.search_button.click()

    def reset(self) -> None:
        with self.page.expect_response(lambda r: '/api/v2/pim/employees' in r.url):
            self.reset_button.click()

    def search_by_name(self, name: str) -> None:
        self.wait_for_list()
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
