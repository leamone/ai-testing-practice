import pytest
from playwright.sync_api import expect
from pages.the_internet import (LoginPage, CheckboxesPage, DropdownPage, DynamicLoadingPage,
                                AddRemovePage, AlertsPage, KeyPressesPage)

pytestmark = pytest.mark.the_internet


# 1. Login with 4 data rows
@pytest.mark.parametrize("username, password, expected_message", [
    ("tomsmith", "SuperSecretPassword!", "You logged into a secure area!"),
    ("tomsmith", "wrong-password", "Your password is invalid!"),
    ("wrong-user", "SuperSecretPassword!", "Your username is invalid!"),
    ("", "", "Your username is invalid!"),
], ids=["valid", "wrong-password", "wrong-username", "empty"])
def test_login(page, username, password, expected_message):
    login = LoginPage(page).open()
    login.login(username, password)
    expect(login.flash).to_contain_text(expected_message)


# 2. Logout after login
def test_logout_returns_to_login_page(page):
    login = LoginPage(page).open()
    login.login("tomsmith", "SuperSecretPassword!")
    login.logout_link.click()
    expect(login.flash).to_contain_text("You logged out of the secure area!")
    expect(page).to_have_url("https://the-internet.herokuapp.com/login")


# 3. Checkboxes can be ticked and unticked
def test_checkboxes_toggle(page):
    boxes = CheckboxesPage(page).open().checkboxes
    first, second = boxes.nth(0), boxes.nth(1)
    expect(first).not_to_be_checked()
    expect(second).to_be_checked()
    first.check()
    second.uncheck()
    expect(first).to_be_checked()
    expect(second).not_to_be_checked()


# 4. Dropdown: each option can be selected
@pytest.mark.parametrize("value, label", [("1", "Option 1"), ("2", "Option 2")])
def test_dropdown_select(page, value, label):
    dropdown = DropdownPage(page).open().dropdown
    dropdown.select_option(label=label)
    expect(dropdown).to_have_value(value)


# 5. Dynamic loading: wait for content that appears after a delay (no sleep!)
@pytest.mark.parametrize("example", [1, 2], ids=["hidden-element", "rendered-later"])
def test_dynamic_loading_waits_for_text(page, example):
    loading = DynamicLoadingPage(page).open(example)
    loading.start_button.click()
    # expect() waits automatically (default 5 s); the demo needs ~5 s, so allow 10 s
    expect(loading.finish_text).to_have_text("Hello World!", timeout=10_000)


# 6. Add and remove elements
@pytest.mark.parametrize("count", [1, 3])
def test_add_elements(page, count):
    page_obj = AddRemovePage(page).open()
    for _ in range(count):
        page_obj.add_button.click()
    expect(page_obj.delete_buttons).to_have_count(count)


# 7. Remove an added element
def test_remove_element(page):
    page_obj = AddRemovePage(page).open()
    page_obj.add_button.click()
    page_obj.delete_buttons.first.click()
    expect(page_obj.delete_buttons).to_have_count(0)


# 8. JavaScript alert is accepted
def test_js_alert(page):
    alerts = AlertsPage(page).open()
    page.once("dialog", lambda dialog: dialog.accept())
    alerts.click("Click for JS Alert")
    expect(alerts.result).to_have_text("You successfully clicked an alert")


# 9. JavaScript confirm: OK and Cancel
@pytest.mark.parametrize("accept, expected", [
    (True, "You clicked: Ok"),
    (False, "You clicked: Cancel"),
], ids=["ok", "cancel"])
def test_js_confirm(page, accept, expected):
    alerts = AlertsPage(page).open()
    page.once("dialog", lambda dialog: dialog.accept() if accept else dialog.dismiss())
    alerts.click("Click for JS Confirm")
    expect(alerts.result).to_have_text(expected)


# 10. Key presses are detected
@pytest.mark.parametrize("key, shown", [("a", "A"), ("Enter", "ENTER"), ("Tab", "TAB")])
def test_key_presses(page, key, shown):
    keys = KeyPressesPage(page).open()
    keys.target.click()
    page.keyboard.press(key)
    expect(keys.result).to_have_text(f"You entered: {shown}")
