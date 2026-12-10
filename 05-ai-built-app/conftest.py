import os
import pytest

APP_URL = os.environ.get("APP_URL", "https://track-id-arrival-oracle.lovable.app")


@pytest.fixture
def app(page):
    """Opens the tracking page and gives it to the test."""
    page.goto(APP_URL)
    return page


def search(page, tracking_id):
    """Types a tracking ID and clicks Track, like a user would."""
    page.get_by_test_id("tracking-input").fill(tracking_id)
    page.get_by_test_id("track-button").click()
