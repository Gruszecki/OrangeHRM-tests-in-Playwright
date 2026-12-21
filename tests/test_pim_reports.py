import re
import uuid

import pytest
from playwright.sync_api import Page, expect

from pages import AddReportPage, DashboardPage, EmployeeListPage, ReportPage, ReportsPage


def test_add_report_for_college_undergraduates_with_skills(dashboard: DashboardPage):
    page = dashboard.page
    report_name = f'College Undergraduates Skills {uuid.uuid4().hex[:8]}'

    dashboard.go_to_menu('PIM')
    expect(page).to_have_url(re.compile(re.escape(EmployeeListPage.PATH)))
    EmployeeListPage(page).go_to_tab('Reports')
    expect(page).to_have_url(re.compile(re.escape(ReportsPage.PATH)))

    ReportsPage(page).add_button.click()
    add_report = AddReportPage(page)
    expect(page).to_have_url(re.compile(re.escape(AddReportPage.PATH)))
    expect(add_report.title).to_have_text('Add Report')

    add_report.report_name_input.fill(report_name)
    add_report.add_selection_criterion('Education', 'College Undergraduate')
    add_report.add_display_field('Skills', 'Skill')
    add_report.include_header_switch.click()

    expect(add_report.selected_criteria).to_have_text(['Education'])
    expect(add_report.select_for('Education')).to_have_text('College Undergraduate')
    expect(add_report.selected_field_groups).to_have_text(['Skills'])
    expect(add_report.selected_fields).to_have_text(['Skill'])

    add_report.save_button.click()

    report = ReportPage(page)
    expect(page).to_have_url(re.compile(r'/pim/displayPredefinedReport/\d+'))
    expect(report.title).to_have_text(report_name)
    # With 'Include Header' on, the report shows the group name above the field column.
    expect(report.column_headers).to_have_text(['Skills', 'Skill'])


# Service Period (years) and Age Group (years) accept whole numbers from 0 to 99.
NUMERIC_CRITERIA = ['Service Period', 'Age Group']

SINGLE_VALUE_CASES = [
    pytest.param('-1', ['Should be a number'], id='minus-1'),
    pytest.param('0', [], id='0'),
    pytest.param('99', [], id='99'),
    pytest.param('100', ['Should be less than 100'], id='100'),
    pytest.param('a', ['Should be a number'], id='letter'),
    pytest.param(' ', ['Required'], id='space'),
    pytest.param('001', [], id='leading-zeros'),
]


@pytest.fixture
def add_report(logged_in_page: Page) -> AddReportPage:
    add_report = AddReportPage(logged_in_page)
    add_report.open()
    return add_report


def submit_without_report_name(add_report: AddReportPage) -> None:
    # Report Name is left empty, so Save only runs the form validation and never creates a report.
    add_report.save_button.click()
    expect(add_report.report_name_error).to_have_text('Required')
    expect(add_report.page).to_have_url(re.compile(re.escape(AddReportPage.PATH)))


def expect_criterion_errors(add_report: AddReportPage, criterion: str, expected: list[str]) -> None:
    errors = add_report.criterion_errors(criterion)
    if expected:
        expect(errors).to_have_text(expected)
    else:
        expect(errors).to_have_count(0)


@pytest.mark.parametrize('criterion', NUMERIC_CRITERIA)
@pytest.mark.parametrize('operator', ['Less Than', 'Greater Than'])
@pytest.mark.parametrize('value, expected_errors', SINGLE_VALUE_CASES)
def test_numeric_criterion_single_value_validation(
    add_report: AddReportPage, criterion, operator, value, expected_errors
):
    add_report.add_criterion(criterion)
    add_report.set_numeric_criterion(criterion, operator, value)

    submit_without_report_name(add_report)

    expect_criterion_errors(add_report, criterion, expected_errors)


@pytest.mark.parametrize('criterion', NUMERIC_CRITERIA)
@pytest.mark.parametrize('value, expected_errors', SINGLE_VALUE_CASES)
def test_numeric_criterion_range_value_validation(add_report: AddReportPage, criterion, value, expected_errors):
    # Pair each value with a valid partner so only the value under test can cause an error:
    # the top values (99, 100) are checked as the upper bound against 0, the rest as the lower bound against 99.
    lower, upper = ('0', value) if value in ('99', '100') else (value, '99')
    add_report.add_criterion(criterion)
    add_report.set_numeric_criterion(criterion, 'Range', lower, upper)

    submit_without_report_name(add_report)

    expect_criterion_errors(add_report, criterion, expected_errors)


@pytest.mark.parametrize('criterion', NUMERIC_CRITERIA)
def test_numeric_criterion_range_upper_bound_smaller_than_lower(add_report: AddReportPage, criterion):
    add_report.add_criterion(criterion)
    add_report.set_numeric_criterion(criterion, 'Range', '10', '5')

    submit_without_report_name(add_report)

    expect_criterion_errors(
        add_report, criterion, ['Should be less than upper bound', 'Should be greater than lower bound']
    )


@pytest.mark.parametrize('criterion', NUMERIC_CRITERIA)
def test_numeric_criterion_valid_range(add_report: AddReportPage, criterion):
    add_report.add_criterion(criterion)
    add_report.set_numeric_criterion(criterion, 'Range', '0', '99')

    submit_without_report_name(add_report)

    expect_criterion_errors(add_report, criterion, [])
