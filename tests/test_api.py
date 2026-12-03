"""Exercise product behavior through HTTP, including invalid and repeated feedback."""

from uuid import uuid4

import pytest


def create(client):
    response = client.post("/carousels", json={
        "name": "Three offers", "total_alternatives": 3, "visible_count": 2,
    })
    assert response.status_code == 200
    return response.json()


def test_complete_carousel_lifecycle(client):
    carousel = create(client)
    cid = carousel["id"]
    assert len(carousel["alternatives"]) == 3
    feedback = {"carousel_id": cid, "round": 1, "displayed": [1, 2], "clicked": 1, "reward": 1}
    assert client.post("/interactions", json=feedback).status_code == 200
    saved = client.get(f"/carousels/{cid}").json()
    first, second, third = saved["alternatives"]
    assert (first["alpha"], first["beta"], first["impressions"], first["clicks"]) == (2, 1, 1, 1)
    assert (second["alpha"], second["beta"], second["impressions"], second["clicks"]) == (1, 2, 1, 0)
    assert (third["alpha"], third["beta"], third["impressions"]) == (1, 1, 0)
    assert saved["round_number"] == 2
    assert len(saved["interactions"]) == 1
    assert client.post("/interactions", json=feedback).status_code == 409
    feedback.update(round=2, clicked=None, reward=0)
    assert client.post("/interactions", json=feedback).status_code == 200
    saved = client.get(f"/carousels/{cid}").json()
    assert saved["alternatives"][0]["beta"] == 2
    assert len(saved["interactions"]) == 2
    reset = client.put(f"/carousels/{cid}/reset").json()
    assert reset["round_number"] == 1
    assert reset["interactions"] == []
    assert all(a["alpha"] == a["beta"] == 1 and a["clicks"] == a["impressions"] == 0 for a in reset["alternatives"])
    assert client.delete(f"/carousels/{cid}").status_code == 200
    assert client.get(f"/carousels/{cid}").status_code == 404
    assert client.get("/carousels").json() == []


@pytest.mark.parametrize("overrides", [
    {"name": "   "}, {"visible_count": 4}, {"visible_count": 0},
    {"total_alternatives": 0}, {"total_alternatives": 101},
])
def test_invalid_carousel_is_rejected(client, overrides):
    payload = {"name": "Offers", "total_alternatives": 3, "visible_count": 2} | overrides
    assert client.post("/carousels", json=payload).status_code == 422
    assert client.get("/carousels").json() == []


@pytest.mark.parametrize("overrides", [
    {"displayed": [1, 1]}, {"displayed": [1]}, {"displayed": [1, 99]},
    {"clicked": 3}, {"reward": 0}, {"reward": 2}, {"round": 0},
])
def test_bad_feedback_does_not_change_state(client, overrides):
    carousel = create(client)
    payload = {"carousel_id": carousel["id"], "round": 1, "displayed": [1, 2], "clicked": 1, "reward": 1} | overrides
    assert client.post("/interactions", json=payload).status_code == 422
    assert client.get(f"/carousels/{carousel['id']}").json() == carousel


def test_feedback_for_missing_carousel_returns_404(client):
    response = client.post("/interactions", json={
        "carousel_id": str(uuid4()), "round": 1, "displayed": [1, 2], "clicked": None, "reward": 0,
    })
    assert response.status_code == 404


def test_health_and_unknown_ids(client):
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/carousels/not-a-uuid").status_code == 422
    cid = str(uuid4())
    assert client.put(f"/carousels/{cid}/reset").status_code == 404
    assert client.delete(f"/carousels/{cid}").status_code == 404


def test_manual_update_validates_all_alternatives_before_writing(client):
    carousel = create(client)
    response = client.put(f"/carousels/{carousel['id']}", json={"alternatives": [
        {"alt_id": 1, "title": "Changed"}, {"alt_id": 999, "title": "Unknown"},
    ]})
    assert response.status_code == 422
    assert client.get(f"/carousels/{carousel['id']}").json() == carousel
