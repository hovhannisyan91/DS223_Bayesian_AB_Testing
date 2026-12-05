"""Check the actual frontend image against its API and PostgreSQL services.

Run from the repository root after Compose starts:
    docker compose -f app/docker-compose.yaml exec -T frontend uv run python - < tests/check_container_ui.py

This script creates and deletes only its own temporary project.
"""

import os
import sys

import requests
from streamlit.testing.v1 import AppTest


def main() -> None:
    """Exercise creation, both feedback choices, analytics, reset and deletion."""
    base = os.environ.get("API_URL", "http://backend:8000").rstrip("/")

    def call(method, path, **kwargs):
        response = requests.request(method, base + path, timeout=10, **kwargs)
        response.raise_for_status()
        return response.json()

    original_ids = {project["id"] for project in call("GET", "/carousels")}
    page = AppTest.from_file("/app/main.py", default_timeout=20).run()
    assert not page.exception
    page.button[0].click().run()
    assert not page.exception
    created_ids = {project["id"] for project in call("GET", "/carousels")} - original_ids
    assert len(created_ids) == 1
    cid = created_ids.pop()
    try:
        assert page.session_state.active_carousel_id == cid
        page.switch_page("pages/Interaction.py").run()
        assert not page.exception
        next(button for button in page.button if button.label == "Click").click().run()
        assert not page.exception
        saved = call("GET", f"/carousels/{cid}")
        assert [(option["alpha"], option["beta"]) for option in saved["alternatives"]] == [(2, 1), (1, 2), (1, 1)]
        next(button for button in page.button if button.label == "No click / Next round").click().run()
        assert not page.exception
        page.switch_page("pages/Analytics.py").run()
        assert not page.exception
        metrics = {metric.label: metric.value for metric in page.metric}
        assert metrics["Total Clicks"] == "1"
        assert metrics["Total Impressions"] == "4"
        assert metrics["Average Reward"] == "50.00%"
        page.switch_page("pages/Create_Carousels.py").run()
        next(button for button in page.button if button.label == "Reset selected carousel").click().run()
        assert not page.exception
        reset = call("GET", f"/carousels/{cid}")
        assert reset["round_number"] == 1 and reset["interactions"] == []
        assert all(option["alpha"] == option["beta"] == 1 for option in reset["alternatives"])
        next(button for button in page.button if button.label == "Delete selected carousel").click().run()
        assert not page.exception
        assert {project["id"] for project in call("GET", "/carousels")} == original_ids
        print(f"Container UI and API flow passed on Python {sys.version.split()[0]}.")
    finally:
        response = requests.delete(base + f"/carousels/{cid}", timeout=10)
        assert response.status_code in (200, 404)


if __name__ == "__main__":
    main()
