from pathlib import Path

import pytest
from PIL import Image, ImageChops
from conftest import search

# Python Playwright has no built-in toHaveScreenshot (that is JavaScript only),
# so this test does the same thing by hand with Pillow:
#   1st run: saves a screenshot as the "baseline" (approved picture) and skips.
#   Later runs: takes a new screenshot and fails if it differs too much.
# To accept a new look on purpose, delete the baseline file and run again.

BASELINE_DIR = Path(__file__).parent / "baselines"
MAX_DIFFERENT_PIXELS = 0.01  # allow 1% of pixels to differ (small rendering noise)


def compare_with_baseline(page, name):
    BASELINE_DIR.mkdir(exist_ok=True)
    baseline = BASELINE_DIR / f"{name}.png"
    actual = BASELINE_DIR / f"{name}-actual.png"
    page.set_viewport_size({"width": 1280, "height": 800})
    page.screenshot(path=str(actual), full_page=True)

    if not baseline.exists():
        actual.rename(baseline)
        pytest.skip(f"Baseline created: {baseline.name}. Check it by eye, then commit it.")

    old, new = Image.open(baseline).convert("RGB"), Image.open(actual).convert("RGB")
    if old.size != new.size:
        pytest.fail(f"Page size changed: {old.size} -> {new.size}. See {actual.name}")

    diff = ImageChops.difference(old, new).convert("L").point(lambda p: 255 if p > 30 else 0)
    changed = diff.histogram()[255] / (old.width * old.height)
    if changed > MAX_DIFFERENT_PIXELS:
        diff.save(BASELINE_DIR / f"{name}-diff.png")
        pytest.fail(f"{changed:.1%} of pixels changed. Compare {baseline.name} and {actual.name}")
    actual.unlink()


@pytest.mark.visual
def test_start_page_looks_the_same(app):
    compare_with_baseline(app, "start-page")


@pytest.mark.visual
def test_result_page_looks_the_same(app):
    search(app, "LV123")
    app.get_by_test_id("history-table").wait_for()
    compare_with_baseline(app, "result-page")
