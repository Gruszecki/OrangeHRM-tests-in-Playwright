import re

from playwright.sync_api import Locator, Page

from pages.base_page import BasePage


class ReportsPage(BasePage):
    PATH = '/pim/viewDefinedPredefinedReports'

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.add_button = page.get_by_role('button', name='Add')


class AddReportPage(BasePage):
    PATH = '/pim/definePredefinedReport'

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.title = page.locator('.orangehrm-main-title')
        self.report_name_input = self._field('Report Name').locator('input')
        self.report_name_error = self._field('Report Name').locator('.oxd-input-field-error-message')
        self.selection_criteria_select = self.select_for('Selection Criteria')
        self.include_select = self.select_for('Include')
        self.display_field_group_select = self.select_for('Select Display Field Group')
        self.display_field_select = self.select_for('Select Display Field')
        self.dropdown_options = page.get_by_role('option')
        self.selected_criteria = page.locator('.orangehrm-report-criteria-name')
        self.selected_field_groups = page.locator('.orangehrm-report-field-name')
        self.selected_fields = page.locator('.oxd-multiselect-chips-selected')
        self.include_header_switch = page.locator('.orangehrm-report-field .oxd-switch-input')
        self.save_button = page.get_by_role('button', name='Save')

    def _field(self, label: str) -> Locator:
        # Match the label exactly: 'Select Display Field' is also part of 'Select Display Field Group',
        # and a dropdown can show the same text as a label (e.g. 'Education').
        exact_label = self.page.locator('label').filter(has_text=re.compile(f'^{re.escape(label)}$'))
        return self.page.locator('.oxd-input-group').filter(has=exact_label)

    def select_for(self, label: str) -> Locator:
        return self._field(label).locator('.oxd-select-text')

    def _add_button_for(self, label: str) -> Locator:
        # The '+' button sits in the form group right after the dropdown.
        return self._field(label).locator('xpath=following-sibling::div//button')

    def select_option(self, select: Locator, option: str) -> None:
        select.click()
        self.dropdown_options.get_by_text(option, exact=True).click()

    def add_criterion(self, criterion: str) -> None:
        """Add a selection criterion row (e.g. 'Education') without choosing its value."""
        self.select_option(self.selection_criteria_select, criterion)
        self._add_button_for('Selection Criteria').click()

    def add_selection_criterion(self, criterion: str, value: str) -> None:
        """Add a criterion (e.g. 'Education') and choose its value (e.g. 'College Undergraduate')."""
        self.add_criterion(criterion)
        self.select_option(self.select_for(criterion), value)

    def _criterion_cell(self, criterion: str) -> Locator:
        return self.page.locator('.orangehrm-report-criteria').filter(
            has=self.page.get_by_text(criterion, exact=True)
        )

    def criterion_operator_select(self, criterion: str) -> Locator:
        """The operator dropdown (Less Than / Greater Than / Range) of a numeric criterion."""
        return self._criterion_cell(criterion).locator('xpath=following-sibling::div[1]').locator('.oxd-select-text')

    def _criterion_range(self, criterion: str) -> Locator:
        return self._criterion_cell(criterion).locator('xpath=following-sibling::div[2]')

    def criterion_inputs(self, criterion: str) -> Locator:
        """The value input(s) of a numeric criterion: one for Less/Greater Than, two for Range."""
        return self._criterion_range(criterion).locator('input')

    def criterion_errors(self, criterion: str) -> Locator:
        return self._criterion_range(criterion).locator('.oxd-input-field-error-message')

    def set_numeric_criterion(self, criterion: str, operator: str, *values: str) -> None:
        """Fill a numeric criterion such as 'Service Period' or 'Age Group', e.g. ('Range', '10', '20')."""
        self.select_option(self.criterion_operator_select(criterion), operator)
        inputs = self.criterion_inputs(criterion)
        for index, value in enumerate(values):
            inputs.nth(index).fill(value)

    def add_display_field(self, group: str, field: str) -> None:
        """Add a field (e.g. 'Skill') from a display field group (e.g. 'Skills') as a report column."""
        self.select_option(self.display_field_group_select, group)
        self.select_option(self.display_field_select, field)
        self._add_button_for('Select Display Field').click()


class ReportPage(BasePage):
    """A saved report, as shown after saving it or opening it from the reports list."""

    def __init__(self, page: Page) -> None:
        super().__init__(page)
        self.title = page.locator('.oxd-layout-context h6').first
        self.table = page.locator('.oxd-report-table')
        self.column_headers = self.table.locator('.header-content')
