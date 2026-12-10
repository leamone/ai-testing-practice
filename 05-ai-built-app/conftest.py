import os
import pytest

# The address of your deployed app. Set it once in the terminal, e.g.
#   PowerShell:  $env:APP_URL = "https://your-app.lovable.app"
# or replace the default value below with your own URL.
APP_URL = os.environ.get("APP_URL", "https://your-app.lovable.app")


@pytest.fixture
def app(page):
    """Opens the tracking page and gives it to the test."""
    page.goto(APP_URL)
    return page


def search(page, tracking_id):
    """Types a tracking ID and clicks Track, like a user would."""
    page.get_by_test_id("tracking-input").fill(tracking_id)
    page.get_by_test_id("track-button").click()
