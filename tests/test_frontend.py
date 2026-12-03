"""Test Streamlit actions against the real API through an in-process client."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import api_client
import bandit_utils

MAIN = Path(__file__).resolve().parents[1] / "app/front/main.py"


@pytest.fixture
def frontend_api(client, monkeypatch):
    def request(method, path, **kwargs):
        response = client.request(method, path, **kwargs)
        if response.is_error:
            raise api_client.APIError(f"API returned {response.status_code}")
        return response.json()

    monkeypatch.setattr(api_client, "request", request)
    return client


def test_create_example_and_delete_through_ui(frontend_api):
    existing = frontend_api.post("/carousels", json={
        "name": "Existing project", "total_alternatives": 3, "visible_count": 2,
    }).json()
    page = AppTest.from_file(MAIN, default_timeout=15).run()
    assert not page.exception
    page.button[0].click().run()
    assert not page.exception
    projects = frontend_api.get("/carousels").json()
    assert len(projects) == 2
    cid = page.session_state.active_carousel_id
    assert cid != existing["id"]
    assert page.session_state.carousels[cid]["name"] == "Example: three offers"
    assert page.session_state.carousels[cid]["current_display_ids"] == [1, 2]
    delete_button = next(button for button in page.button if button.label == "Delete selected carousel")
    delete_button.click().run()
    assert not page.exception
    assert [project["id"] for project in frontend_api.get("/carousels").json()] == [existing["id"]]


def test_interaction_and_analytics_pages(frontend_api):
    created = frontend_api.post("/carousels", json={
        "name": "Test", "total_alternatives": 3, "visible_count": 2,
    }).json()
    page = AppTest.from_file(MAIN, default_timeout=15).run()
    page.switch_page("pages/Interaction.py").run()
    assert not page.exception
    next(button for button in page.button if button.label == "Click").click().run()
    assert not page.exception
    saved = frontend_api.get(f"/carousels/{created['id']}").json()
    assert saved["round_number"] == 2
    assert sum(a["clicks"] for a in saved["alternatives"]) == 1
    next(button for button in page.button if button.label == "Resample without update").click().run()
    assert frontend_api.get(f"/carousels/{created['id']}").json() == saved
    next(button for button in page.button if button.label == "No click / Next round").click().run()
    assert not page.exception
    analytics = AppTest.from_file(MAIN, default_timeout=15).run()
    analytics.switch_page("pages/Analytics.py").run()
    assert not analytics.exception
    metrics = {metric.label: metric.value for metric in analytics.metric}
    assert metrics["Total Clicks"] == "1"
    assert metrics["Total Impressions"] == "4"
    assert metrics["Average Reward"] == "50.00%"
    # A fresh Streamlit session also loaded the saved history.
    assert len(analytics.session_state.carousels[created["id"]]["history"]) == 2


def test_api_unavailable_is_shown_in_ui(monkeypatch):
    def unavailable(*args, **kwargs):
        raise api_client.APIError("Cannot reach the backend")

    monkeypatch.setattr(api_client, "request", unavailable)
    page = AppTest.from_file(MAIN, default_timeout=15).run()
    assert not page.exception
    assert "Cannot reach the backend" in page.error[0].value


def test_beta_curve_for_uniform_prior():
    curve = bandit_utils.beta_pdf_points(1, 1, 10)
    assert len(curve) == 10
    assert all(abs(density - 1.0) < 1e-10 for density in curve["density"])
