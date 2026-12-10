# Automation basics on demo sites

Practice project for strong Playwright and pytest basics: locators, automatic waits, fixtures, parametrize, page objects, parallel runs in CI and a JUnit report. Both sites are built for testers to practise automation on.

| Site | What it is | Tests |
| --- | --- | --- |
| [The Internet](https://the-internet.herokuapp.com) | Many small pages with hard UI cases: logins, alerts, dynamic loading, key presses | 10 test functions, 19 test cases |
| [Sauce Demo](https://www.saucedemo.com) | A demo web shop: login, products, sorting, cart, checkout | 10 test functions, 18 test cases |

**Why:** AI testing still needs normal automation. Weak basics make every AI test flaky.

---

## What the tests cover

### The Internet

| # | Test | What it practises |
| --- | --- | --- |
| 1 | Login: valid, wrong password, wrong username, empty | Parametrize with 4 data rows |
| 2 | Logout returns to the login page | Navigation, URL checks |
| 3 | Checkboxes can be ticked and unticked | State assertions |
| 4 | Dropdown options can be selected | Select elements |
| 5 | Dynamic loading: hidden element / element added later | **Automatic waits instead of sleep** |
| 6 | Add 1 or 3 elements | Counting elements |
| 7 | Remove an added element | Dynamic content |
| 8 | JavaScript alert is accepted | Browser dialogs |
| 9 | JavaScript confirm: OK and Cancel | Dialogs + parametrize |
| 10 | Key presses are detected | Keyboard input |

### Sauce Demo

| # | Test | What it practises |
| --- | --- | --- |
| 1 | Login: valid, wrong password, empty user, locked user | Parametrize with 4 data rows |
| 2 | Shop shows 6 products | Fixture for a logged-in user |
| 3 | Sort by price, low→high and high→low | Reading values and checking order |
| 4 | Sort by name, A→Z and Z→A | Same, for text |
| 5 | Adding 1 or 2 products updates the cart badge | Parametrize with lists |
| 6 | Removing a product clears the badge | Hidden-element assertions |
| 7 | Cart contains the added product | Moving between pages |
| 8 | Full checkout ends with "Thank you for your order!" | End-to-end happy path |
| 9 | Checkout form shows an error for each missing field | Form validation |
| 10 | Logout, then the shop is protected | Security / access check |

---

## How the code is built

| Concept | Where | Simple explanation |
| --- | --- | --- |
| **Page objects** | `pages/` | One class per page that knows *how* to use it (locators, clicks). Tests only say *what* they want, e.g. `login.login("tomsmith", ...)`. If a page changes, the fix is in one place. |
| **Fixtures** | `conftest.py` | `sauce_logged_in` logs in before a test starts, so each shop test doesn't repeat the login steps. Playwright's `page` fixture gives every test a fresh browser page. |
| **Parametrize** | `@pytest.mark.parametrize` | One test function runs with several data rows, e.g. 4 login cases. |
| **Robust locators** | page objects | Role and label locators (`get_by_role("button", name="Login")`) find elements the way a user sees them, so they break less than CSS paths. |
| **Automatic waits** | `expect(...)` | Playwright waits until a condition is true (up to a timeout), so there is no `time.sleep()` and fewer flaky tests. |
| **Parallel runs** | `-n 4` (pytest-xdist) | Tests run on 4 workers at the same time, so the suite finishes faster. Each test is independent, which makes this safe. |
| **JUnit report** | `--junitxml=report.xml` | A standard XML test report that CI tools can read and show. |

---

## CI: GitHub Actions

The workflow `.github/workflows/automation-tests.yml` runs on every push:

1. Installs Python, the libraries and Chromium
2. Runs all tests in parallel on 4 workers
3. Saves the JUnit report as a downloadable artifact
4. Publishes the report as a test summary on GitHub

**Latest result:** _[e.g. 37 passed in 45 s, with a link to the Actions run]_

---

## Bugs found

Bug reporting

The task also included finding and logging 3 real bugs on a site with planted bugs (for example Sauce Demo with problem_user, or Sweet Shop). I have not done this exploratory part yet.

Instead, BUGS.md contains the bug report template I would use: title, severity, environment, steps to reproduce, expected and actual result, and evidence. Each bug would also be logged as an issue on a board (GitHub Issues).

---

## How to run

From this folder:

```
python -m pip install -r requirements.txt
python -m playwright install chromium
python -m pytest -v                              # all tests
python -m pytest -m saucedemo -v                 # only one site
python -m pytest -n 4 -v --junitxml=report.xml   # parallel + JUnit report
python -m pytest --headed -v                     # watch the browser
```

---

## What I learned

- _[e.g. Role and label locators were more stable than CSS selectors]_
- _[e.g. expect() waits automatically, so dynamic content needed no sleep]_
- _[e.g. Page objects made the tests short and easy to read]_
- _[e.g. Parallel runs need independent tests: each test sets up its own state]_
