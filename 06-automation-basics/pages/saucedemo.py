"""Page objects for https://www.saucedemo.com (a demo web shop)."""
from playwright.sync_api import Page

BASE_URL = "https://www.saucedemo.com"
PASSWORD = "secret_sauce"   # the same password for all demo users


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.username = page.locator("#user-name")
        self.password = page.locator("#password")
        self.login_button = page.locator("#login-button")
        self.error = page.locator("[data-test='error']")

    def open(self):
        self.page.goto(BASE_URL)
        return self

    def login(self, username, password=PASSWORD):
        self.username.fill(username)
        self.password.fill(password)
        self.login_button.click()


class InventoryPage:
    def __init__(self, page: Page):
        self.page = page
        self.items = page.locator(".inventory_item")
        self.item_names = page.locator(".inventory_item_name")
        self.item_prices = page.locator(".inventory_item_price")
        self.sort_dropdown = page.locator(".product_sort_container")
        self.cart_badge = page.locator(".shopping_cart_badge")
        self.cart_link = page.locator(".shopping_cart_link")
        self.menu_button = page.locator("#react-burger-menu-btn")
        self.logout_link = page.locator("#logout_sidebar_link")

    def item(self, name):
        return self.items.filter(has_text=name)

    def add_to_cart(self, name):
        self.item(name).get_by_role("button", name="Add to cart").click()

    def remove_from_cart(self, name):
        self.item(name).get_by_role("button", name="Remove").click()

    def sort_by(self, option_value):
        # values: az, za, lohi, hilo
        self.sort_dropdown.select_option(option_value)

    def prices(self):
        return [float(text.replace("$", "")) for text in self.item_prices.all_inner_texts()]

    def logout(self):
        self.menu_button.click()
        self.logout_link.click()


class CartPage:
    def __init__(self, page: Page):
        self.page = page
        self.items = page.locator(".cart_item")
        self.checkout_button = page.locator("#checkout")


class CheckoutPage:
    def __init__(self, page: Page):
        self.page = page
        self.first_name = page.locator("#first-name")
        self.last_name = page.locator("#last-name")
        self.postal_code = page.locator("#postal-code")
        self.continue_button = page.locator("#continue")
        self.finish_button = page.locator("#finish")
        self.error = page.locator("[data-test='error']")
        self.complete_header = page.locator(".complete-header")

    def fill_details(self, first, last, postal):
        self.first_name.fill(first)
        self.last_name.fill(last)
        self.postal_code.fill(postal)
        self.continue_button.click()
