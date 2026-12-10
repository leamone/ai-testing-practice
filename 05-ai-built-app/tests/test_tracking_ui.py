import pytest
from playwright.sync_api import expect
from conftest import search

# One test per row of the input taxonomy (see TEST_STRATEGY.md).


def test_valid_id_shows_status_eta_and_history(app):
    search(app, "LV123")
    expect(app.get_by_test_id("status")).to_have_text("In transit")
    expect(app.get_by_test_id("eta")).not_to_be_empty()
    expect(app.get_by_test_id("history-table")).to_be_visible()
    # the table has at least one history row
    expect(app.get_by_test_id("history-table").locator("tbody tr").first).to_be_visible()
    expect(app.get_by_test_id("error-message")).to_be_hidden()


def test_unknown_id_shows_not_found_and_no_table(app):
    search(app, "LV999")
    expect(app.get_by_test_id("error-message")).to_have_text("Shipment not found")
    expect(app.get_by_test_id("history-table")).to_be_hidden()


def test_empty_input_shows_validation_message(app):
    search(app, "")
    expect(app.get_by_test_id("error-message")).to_have_text("Please enter a tracking ID")
    expect(app.get_by_test_id("history-table")).to_be_hidden()


def test_500_character_input_is_handled(app):
    search(app, "A" * 500)
    expect(app.get_by_test_id("error-message")).to_be_visible()
    expect(app.get_by_test_id("history-table")).to_be_hidden()


@pytest.mark.parametrize("tracking_id", ["lv123", "  LV123  "])
def test_lowercase_and_spaces_still_find_the_shipment(app, tracking_id):
    # Requirement decision: IDs are not case-sensitive and spaces are ignored.
    search(app, tracking_id)
    expect(app.get_by_test_id("status")).to_have_text("In transit")


def test_script_input_is_not_executed(app):
    popups = []
    app.on("dialog", lambda dialog: (popups.append(dialog.message), dialog.dismiss()))
    search(app, "<script>alert('hacked')</script>")
    expect(app.get_by_test_id("error-message")).to_be_visible()
    assert popups == [], f"Script was executed, popup appeared: {popups}"
    expect(app.get_by_test_id("history-table")).to_be_hidden()


def test_new_search_replaces_old_result(app):
    search(app, "LV123")
    expect(app.get_by_test_id("status")).to_have_text("In transit")
    search(app, "LV999")
    expect(app.get_by_test_id("error-message")).to_have_text("Shipment not found")
    expect(app.get_by_test_id("history-table")).to_be_hidden()
