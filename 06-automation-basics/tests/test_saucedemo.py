import pytest
from playwright.sync_api import expect
from pages.saucedemo import BASE_URL, LoginPage, InventoryPage, CartPage, CheckoutPage

pytestmark = pytest.mark.saucedemo

BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"


# 1. Login with 4 data rows: valid, wrong password, empty user, locked user
@pytest.mark.parametrize("username, password, expected_error", [
    ("standard_user", "secret_sauce", None),
    ("standard_user", "wrong", "Username and password do not match any user in this service"),
    ("", "secret_sauce", "Username is required"),
    ("locked_out_user", "secret_sauce", "Sorry, this user has been locked out."),
], ids=["valid", "wrong-password", "empty-user", "locked-user"])
def test_login(page, username, password, expected_error):
    login = LoginPage(page).open()
    login.login(username, password)
    if expected_error is None:
        expect(page).to_have_url(f"{BASE_URL}/inventory.html")
    else:
        expect(login.error).to_contain_text(expected_error)


# 2. Shop shows 6 products
def test_inventory_shows_six_products(sauce_logged_in):
    expect(sauce_logged_in.items).to_have_count(6)


# 3. Sorting by price
@pytest.mark.parametrize("option, reverse", [("lohi", False), ("hilo", True)], ids=["low-to-high", "high-to-low"])
def test_sort_by_price(sauce_logged_in, option, reverse):
    sauce_logged_in.sort_by(option)
    prices = sauce_logged_in.prices()
    assert prices == sorted(prices, reverse=reverse)


# 4. Sorting by name
@pytest.mark.parametrize("option, reverse", [("az", False), ("za", True)], ids=["a-to-z", "z-to-a"])
def test_sort_by_name(sauce_logged_in, option, reverse):
    sauce_logged_in.sort_by(option)
    names = sauce_logged_in.item_names.all_inner_texts()
    assert names == sorted(names, reverse=reverse)


# 5. Adding products updates the cart badge
@pytest.mark.parametrize("products", [[BACKPACK], [BACKPACK, BIKE_LIGHT]], ids=["one", "two"])
def test_add_to_cart_updates_badge(sauce_logged_in, products):
    for name in products:
        sauce_logged_in.add_to_cart(name)
    expect(sauce_logged_in.cart_badge).to_have_text(str(len(products)))


# 6. Removing the product empties the cart badge
def test_remove_from_cart_clears_badge(sauce_logged_in):
    sauce_logged_in.add_to_cart(BACKPACK)
    sauce_logged_in.remove_from_cart(BACKPACK)
    expect(sauce_logged_in.cart_badge).to_be_hidden()


# 7. Cart contains the added product
def test_cart_contains_added_product(page, sauce_logged_in):
    sauce_logged_in.add_to_cart(BACKPACK)
    sauce_logged_in.cart_link.click()
    cart = CartPage(page)
    expect(cart.items).to_have_count(1)
    expect(cart.items.first).to_contain_text(BACKPACK)


# 8. Full checkout (happy path)
def test_checkout_complete(page, sauce_logged_in):
    sauce_logged_in.add_to_cart(BACKPACK)
    sauce_logged_in.cart_link.click()
    CartPage(page).checkout_button.click()
    checkout = CheckoutPage(page)
    checkout.fill_details("Anna", "Berzina", "LV-1010")
    checkout.finish_button.click()
    expect(checkout.complete_header).to_have_text("Thank you for your order!")


# 9. Checkout form validation
@pytest.mark.parametrize("first, last, postal, error", [
    ("", "Berzina", "LV-1010", "First Name is required"),
    ("Anna", "", "LV-1010", "Last Name is required"),
    ("Anna", "Berzina", "", "Postal Code is required"),
], ids=["no-first-name", "no-last-name", "no-postal-code"])
def test_checkout_validation(page, sauce_logged_in, first, last, postal, error):
    sauce_logged_in.add_to_cart(BACKPACK)
    sauce_logged_in.cart_link.click()
    CartPage(page).checkout_button.click()
    checkout = CheckoutPage(page)
    checkout.fill_details(first, last, postal)
    expect(checkout.error).to_contain_text(error)


# 10. Logout, and the shop is protected after logout
def test_logout_and_shop_is_protected(page, sauce_logged_in):
    sauce_logged_in.logout()
    expect(page).to_have_url(f"{BASE_URL}/")
    page.goto(f"{BASE_URL}/inventory.html")
    expect(LoginPage(page).error).to_contain_text("when you are logged in")
