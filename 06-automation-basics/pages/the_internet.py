"""Page objects for https://the-internet.herokuapp.com

A page object is a small class that knows HOW to use one page (which locators,
which clicks). Tests then only say WHAT they want: login.login("tomsmith", ...).
If the page changes, you fix the locator in ONE place, not in every test.
"""
from playwright.sync_api import Page

BASE_URL = "https://the-internet.herokuapp.com"


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.username = page.get_by_label("Username")
        self.password = page.get_by_label("Password")
        self.login_button = page.get_by_role("button", name="Login")
        self.flash = page.locator("#flash")
        self.logout_link = page.get_by_role("link", name="Logout")

    def open(self):
        self.page.goto(f"{BASE_URL}/login")
        return self

    def login(self, username, password):
        self.username.fill(username)
        self.password.fill(password)
        self.login_button.click()


class CheckboxesPage:
    def __init__(self, page: Page):
        self.page = page
        self.checkboxes = page.locator("#checkboxes input[type=checkbox]")

    def open(self):
        self.page.goto(f"{BASE_URL}/checkboxes")
        return self


class DropdownPage:
    def __init__(self, page: Page):
        self.page = page
        self.dropdown = page.locator("#dropdown")

    def open(self):
        self.page.goto(f"{BASE_URL}/dropdown")
        return self


class DynamicLoadingPage:
    def __init__(self, page: Page):
        self.page = page
        self.start_button = page.get_by_role("button", name="Start")
        self.finish_text = page.locator("#finish")

    def open(self, example):
        # example 1: element is hidden on the page; example 2: element is added later
        self.page.goto(f"{BASE_URL}/dynamic_loading/{example}")
        return self


class AddRemovePage:
    def __init__(self, page: Page):
        self.page = page
        self.add_button = page.get_by_role("button", name="Add Element")
        self.delete_buttons = page.get_by_role("button", name="Delete")

    def open(self):
        self.page.goto(f"{BASE_URL}/add_remove_elements/")
        return self


class AlertsPage:
    def __init__(self, page: Page):
        self.page = page
        self.result = page.locator("#result")

    def open(self):
        self.page.goto(f"{BASE_URL}/javascript_alerts")
        return self

    def click(self, button_text):
        self.page.get_by_role("button", name=button_text).click()


class KeyPressesPage:
    def __init__(self, page: Page):
        self.page = page
        self.target = page.locator("#target")
        self.result = page.locator("#result")

    def open(self):
        self.page.goto(f"{BASE_URL}/key_presses")
        return self
