# Testing an AI-built tracking page: step by step

## 1. Build the app in Lovable

Open lovable.dev (free plan), start a new project and paste this prompt:

> Build a shipment tracking page. The user enters a tracking ID like LV123 and sees status, ETA and a history table. Show an error for unknown IDs.
>
> Use this fixed demo data (no login, no database): LV123 = status "In transit", ETA 2026-12-20, 2 history rows. LV456 = status "Delivered", ETA 2026-12-05, 2 history rows.
>
> Tracking IDs are not case-sensitive and spaces around them are ignored. For an unknown ID show exactly "Shipment not found". For empty input show exactly "Please enter a tracking ID".
>
> Add these data-testid attributes for automated testing: tracking-input (input), track-button (button), status, eta, history-table (table), error-message (error text).

Then click **Publish**. Copy the address (something like `https://your-app.lovable.app`).

Why the extra lines in the prompt: exact error texts and `data-testid` attributes make the app **testable**. Without them, tests have to guess which element is which and break easily.

## 2. Install the tools (once)

Inside this folder:

```
pip install -r requirements.txt
python -m playwright install chromium
```

## 3. Tell the tests where your app is

PowerShell:

```
$env:APP_URL = "https://your-app.lovable.app"
```

(This lasts until you close the terminal. Or edit the default in `conftest.py`.)

## 4. Run the tests

```
pytest -v                       # everything
pytest tests/test_tracking_ui.py -v        # only UI tests
pytest -m "not visual" -v       # everything except screenshots
pytest --headed -v              # watch the browser while it tests
```

- **Visual tests:** the first run saves baselines in `tests/baselines/` and is skipped. Open the PNGs, check they look right, commit them. Later runs compare against them.
- **API tests:** skipped until you set `API_URL` (see the comments in `tests/test_api.py`). If the app has no backend, they stay skipped; that is fine.

## 5. Run in GitHub Actions

1. Copy `ui-tests.yml` to `.github/workflows/ui-tests.yml` at the **top** of your repo.
2. On GitHub: **Settings → Secrets and variables → Actions → Variables → New repository variable**: name `APP_URL`, value your app address.
3. Push. Open the **Actions** tab to see the run.

## 6. The regression experiment

1. Make sure all tests pass on the current version.
2. In Lovable, ask: *"Add a dark mode."* Publish again.
3. Run the suite again.
4. Write down what broke, for example in a results table in the README:

| Test | Before change | After "add dark mode" | Bug or expected? |
| --- | --- | --- | --- |
| test_unknown_id | Pass | ? | |
| visual start page | Pass | ? | Expected (colours changed) |
| … | | | |

A failed visual test is expected (the colours changed on purpose): update the baseline. A failed functional test is a **regression**: the AI changed something nobody asked for.
