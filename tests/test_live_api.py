"""Optional concurrency check against a running stack, using only its own project."""

import os
from concurrent.futures import ThreadPoolExecutor

import pytest
import requests


@pytest.mark.skipif(not os.getenv("LIVE_API_URL"), reason="Set LIVE_API_URL for the running-stack check")
def test_concurrent_feedback_is_recorded_once():
    base = os.environ["LIVE_API_URL"].rstrip("/")

    def call(method, path, **kwargs):
        return requests.request(method, base + path, timeout=10, **kwargs)

    response = call("POST", "/carousels", json={
        "name": "Concurrency check", "total_alternatives": 3, "visible_count": 2,
    })
    response.raise_for_status()
    cid = response.json()["id"]
    try:
        payload = {"carousel_id": cid, "round": 1, "displayed": [1, 2], "clicked": 1, "reward": 1}
        with ThreadPoolExecutor(max_workers=2) as workers:
            responses = list(workers.map(lambda _: call("POST", "/interactions", json=payload), range(2)))
        assert sorted(response.status_code for response in responses) == [200, 409]
        saved = call("GET", f"/carousels/{cid}").json()
        assert saved["round_number"] == 2
        assert len(saved["interactions"]) == 1
        assert sum(a["clicks"] for a in saved["alternatives"]) == 1
        assert sum(a["impressions"] for a in saved["alternatives"]) == 2
    finally:
        call("DELETE", f"/carousels/{cid}").raise_for_status()
