# Testing a web app built by AI

I asked an AI app builder ([Lovable](https://lovable.dev/)) to create a shipment tracking page from one chat prompt, published it, and then tested it like a real product: test strategy, automated UI tests, accessibility and visual checks, and a test run in GitHub Actions on every push.

Then I asked the AI for one small change ("add a dark mode") and re-ran all the tests to see what broke.

---

## Why this matters

Teams now use AI builders to create real web pages. That brings a new release risk: **when someone changes the prompt, the AI can rewrite code anywhere**, not just where the change was requested. Nobody wrote the code by hand, so nobody knows exactly what changed.

An automated regression suite is the safety net. It answers one question after every AI-generated release: **does everything that worked before still work?**

---

## The app under test

A single page where a user enters a tracking ID (like `LV123`) and sees:

- the shipment **status**
- the **ETA** (estimated time of arrival)
- a **history table** of shipment events
- an error message for unknown IDs

**The prompt I gave the AI builder:**

> Build a shipment tracking page. The user enters a tracking ID like LV123 and sees status, ETA and a history table. Show an error for unknown IDs.

I added a few extra instructions to make the app **testable**: fixed demo data, exact error texts ("Shipment not found", "Please enter a tracking ID"), and `data-testid` labels on the important elements. Without these, tests have to guess which element is which, and they break easily. Asking for testability up front is part of the tester's job.

**Live app:** _[shipment tracking page](https://track-id-arrival-oracle.lovable.app)_

---

## What I did

| Step | What | Where |
| --- | --- | --- |
| 1 | Built and published the app with an AI builder | Lovable |
| 2 | Wrote a test strategy: features, risks and an input taxonomy | `TEST_STRATEGY.md` |
| 3 | Automated UI tests with Playwright, one per taxonomy row | `tests/test_tracking_ui.py` |
| 4 | API tests for status codes and data shape (Pydantic) (Not tested as I don't have real backend) | `tests/test_api.py` |
| 5 | Accessibility checks with axe-core | `tests/test_accessibility.py` |
| 5 | Visual comparison against approved screenshots | `tests/test_visual.py` |
| 6 | Tests run automatically in GitHub Actions on every push | `.github/workflows/ui-tests.yml` |
| 7 | Regression experiment: asked the AI for dark mode, re-ran everything | Results below |

---

## Input taxonomy: what the tests cover

I grouped the possible inputs into classes (equivalence partitioning) and tested each one, including the edges and attacks:

| Input class | Example | Expected result |
| --- | --- | --- |
| Valid ID | `LV123` | Status, ETA and history table shown |
| Unknown ID | `LV999` | "Shipment not found", no table |
| Empty input | _(nothing)_ | "Please enter a tracking ID" |
| Very long input | 500 characters | Error shown, page does not break |
| Lowercase | `lv123` | Same result as `LV123` |
| Extra spaces | `  LV123  ` | Same result as `LV123` |
| Script text (security) | `<script>alert('hacked')</script>` | Shown as text, never executed |
| Two searches in a row | `LV123`, then `LV999` | Second result fully replaces the first |

**Open question I found:** the original prompt did not say whether tracking IDs are case-sensitive. I decided they are not, and wrote it into the tests. In a real team, I would confirm this with the product owner.

---

## Types of tests

| Type | What it checks | Tool |
| --- | --- | --- |
| **UI tests** | The page works for each input class | Playwright (Python) |
| **API tests** | The backend returns the right status code and data shape (only if the app has a backend) | Playwright request + Pydantic |
| **Accessibility** | People using a screen reader or keyboard can use the page (0 violations expected) | axe-core |
| **Visual** | The page looks the same as the approved screenshot | Playwright screenshots + Pillow |
| **CI** | All of the above (except visual) run automatically on every push | GitHub Actions |

Visual tests run only on my laptop.

---

## Regression experiment: "Add a dark mode"

**What I did:** all tests passed on the first version. Then I asked the AI builder for one change: *"Add a dark mode."* I published the new version and ran the same test suite again, without changing any tests.

**Results:**

| Test | Before change | After "add dark mode" | Bug or expected? |
| --- | --- | --- | --- |
| Valid ID shows status, ETA, history | Pass | _[result]_ | |
| Unknown ID shows "Shipment not found" | Pass | _[result]_ | |
| Empty input shows validation message | Pass | _[result]_ | |
| 500-character input handled | Pass | _[result]_ | |
| Lowercase ID works | Pass | _[result]_ | |
| ID with spaces works | Pass | _[result]_ | |
| Script input not executed | Pass | _[result]_ | |
| New search replaces old result | Pass | _[result]_ | |
| Accessibility: start page | _[result]_ | _[result]_ | |
| Accessibility: result page | _[result]_ | _[result]_ | |
| Visual: start page | Pass | _[result]_ | Expected (colours changed) |
| Visual: result page | Pass | _[result]_ | Expected (colours changed) |

**What I found:** _[2–3 sentences. For example: "I asked only for dark mode, but X tests failed. Y were expected (visual changes) and Z were regressions: (what broke). The accessibility check found low colour contrast in the dark design." If nothing broke, say so honestly, and note what the tests don't cover yet, such as dark mode itself.]_

---

## What I learned

- **AI-generated code needs a regression suite.** A small request can change code you didn't ask it to touch, so checking only the requested change is not enough.
- **Testability can be requested.** Adding exact error texts and `data-testid` labels to the prompt made the tests stable and easy to write.
- **Not every failed test is a bug.** A visual failure after a design change is expected; a functional failure is a regression. Deciding which is which is the tester's job.
- **My manual testing skills transfer directly.** Equivalence partitioning, boundary values and security inputs worked the same way here; only the execution is automated.

---

## How to run

From this folder (`05-ai-built-app`):

```
python -m pip install -r requirements.txt
python -m playwright install chromium
$env:APP_URL = "https://track-id-arrival-oracle.lovable.app"
python -m pytest -v
```

Useful variations:

```
python -m pytest -m "not visual" -v     # skip the screenshot tests
python -m pytest --headed -v            # watch the browser while it tests
```

The first run of the visual tests saves baseline screenshots in `tests/baselines/`. Later runs compare against them. API tests stay skipped unless `API_URL` is set (see `tests/test_api.py`).

---

## Folder structure

```
05-ai-built-app/
├── README.md               ← this file
├── TEST_STRATEGY.md        ← features, risks, input taxonomy, exit criteria
├── conftest.py             ← app address and shared test helpers
├── pytest.ini              ← pytest settings
├── requirements.txt        ← libraries to install
└── tests/
    ├── test_tracking_ui.py     ← UI tests (one per taxonomy row)
    ├── test_api.py             ← API tests (if the app has a backend)
    ├── test_accessibility.py   ← axe-core accessibility scan
    ├── test_visual.py          ← screenshot comparison
    └── baselines/              ← approved screenshots
```

The GitHub Actions workflow is at the top of the repository: `.github/workflows/ui-tests.yml`.