"""Run a three-offer example against the real API.

From the repository root, with dependencies installed and the API running:
    uv run python examples/carousel_walkthrough.py

Set API_URL to use a different server. This creates a temporary carousel and
deletes only that carousel in finally, even if an assertion fails.
"""

import os
import requests


def main() -> None:
    """Create three offers, record one click and one no-click, and check counts."""
    base = os.getenv("API_URL", "http://localhost:8000").rstrip("/")

    def call(method, path, **kwargs):
        response = requests.request(method, base + path, timeout=10, **kwargs)
        response.raise_for_status()
        return response.json()

    project = call("POST", "/carousels", json={
        "name": "Walkthrough: three offers", "total_alternatives": 3, "visible_count": 2,
    })
    cid = project["id"]
    try:
        call("POST", "/interactions", json={
            "carousel_id": cid, "round": 1, "displayed": [1, 2], "clicked": 1, "reward": 1,
        })
        saved = call("GET", f"/carousels/{cid}")
        print("After clicking offer 1 (offers 1 and 2 displayed):")
        for option in saved["alternatives"]:
            mean = option["alpha"] / (option["alpha"] + option["beta"])
            print(f"Offer {option['alt_id']}: alpha={option['alpha']}, beta={option['beta']}, mean={mean:.3f}")
        assert [(a["alpha"], a["beta"]) for a in saved["alternatives"]] == [(2, 1), (1, 2), (1, 1)]
        call("POST", "/interactions", json={
            "carousel_id": cid, "round": 2, "displayed": [1, 2], "clicked": None, "reward": 0,
        })
        saved = call("GET", f"/carousels/{cid}")
        clicks = sum(a["clicks"] for a in saved["alternatives"])
        views = sum(a["impressions"] for a in saved["alternatives"])
        rounds = len(saved["interactions"])
        assert (clicks, views, rounds) == (1, 4, 2)
        print(f"After a no-click round: clicks={clicks}, impressions={views}, rounds={rounds}")
        print(f"Average reward={clicks / rounds:.0%}; empirical CTR={clicks / views:.0%}")
    finally:
        call("DELETE", f"/carousels/{cid}")
        print("Temporary example deleted.")


if __name__ == "__main__":
    main()
