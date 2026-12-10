from axe_playwright_python.sync_playwright import Axe
from conftest import search


def test_start_page_has_no_accessibility_violations(app):
    results = Axe().run(app)
    assert results.violations_count == 0, results.generate_report()


def test_result_page_has_no_accessibility_violations(app):
    search(app, "LV123")
    app.get_by_test_id("history-table").wait_for()
    results = Axe().run(app)
    assert results.violations_count == 0, results.generate_report()
