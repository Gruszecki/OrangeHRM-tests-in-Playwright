# OrangeHRM tests in Playwright (Python)

UI tests for the [OrangeHRM demo](https://opensource-demo.orangehrmlive.com/web/index.php/auth/login),
written with Playwright + pytest and following the Page Object Model.

## Layout

```
pages/                 Page objects (locators + actions, no assertions)
  base_page.py         Shared layout: top bar, side menu, logout, toasts
  login_page.py
  dashboard_page.py
  pim_page.py          Employee list + Add employee
tests/                 Test cases (assertions live here)
  conftest.py          Fixtures: login_page, logged_in_page, dashboard
  test_login.py
  test_navigation.py
  test_pim.py
```

## Setup

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

## Run

```
pytest                         # all tests, headless
pytest --headed --slowmo 500   # watch the browser
pytest -m smoke                # smoke tests only
pytest --browser firefox       # another browser
pytest -n auto                 # in parallel (needs pytest-xdist)
```

Credentials default to the public demo account (`Admin` / `admin123`);
override with the `ORANGEHRM_USER` and `ORANGEHRM_PASSWORD` environment variables.
