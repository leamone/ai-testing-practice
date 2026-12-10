import os

import pytest
from pydantic import BaseModel, ValidationError

# Only for apps with a backend. Find the real request first:
# open your app, press F12 -> Network tab -> search LV123 -> click the request
# that returns the shipment data. Copy its URL (and the "apikey" header, if any).
#
# Then set them in the terminal, e.g. in PowerShell:
#   $env:API_URL = "https://xxxx.supabase.co/rest/v1/shipments?tracking_id=eq.{id}"
#   $env:API_KEY = "the public anon key from the request headers"
API_URL = os.environ.get("API_URL")          # {id} is replaced with the tracking ID
API_KEY = os.environ.get("API_KEY", "")

pytestmark = pytest.mark.skipif(not API_URL, reason="API_URL not set (app has no backend, or not found yet)")


class HistoryEntry(BaseModel):
    date: str
    event: str


class Shipment(BaseModel):
    # Adjust the field names to what your API really returns
    tracking_id: str
    status: str
    eta: str
    history: list[HistoryEntry]


def get(page, tracking_id):
    headers = {"apikey": API_KEY, "Authorization": f"Bearer {API_KEY}"} if API_KEY else {}
    return page.request.get(API_URL.format(id=tracking_id), headers=headers)


def test_known_id_returns_200_and_valid_schema(page):
    response = get(page, "LV123")
    assert response.status == 200
    data = response.json()
    item = data[0] if isinstance(data, list) else data   # Supabase returns a list
    try:
        Shipment(**item)
    except ValidationError as error:
        pytest.fail(f"Response does not match the expected schema:\n{error}")


def test_unknown_id_returns_no_shipment(page):
    response = get(page, "LV999")
    assert response.status in (200, 404)
    if response.status == 200:
        assert response.json() in ([], None, {}), "Unknown ID should return no data"
