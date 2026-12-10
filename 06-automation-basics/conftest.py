import pytest
from pages import saucedemo


@pytest.fixture
def sauce_logged_in(page):
    """Fixture: opens Sauce Demo and logs in as standard_user before the test starts.
    Every test that needs a logged-in shop just asks for 'sauce_logged_in'."""
    saucedemo.LoginPage(page).open().login("standard_user")
    return saucedemo.InventoryPage(page)
