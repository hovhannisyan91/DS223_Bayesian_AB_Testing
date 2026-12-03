"""Execute copyable tutorial examples so they stay aligned with their outputs."""

import re
import sys
import types
from pathlib import Path

from fastapi.testclient import TestClient

CONTENT = Path(__file__).resolve().parents[1] / "tutorial/content"


def test_practice_api_does_not_mutate_on_invalid_click(monkeypatch):
    source = (CONTENT / "06_backend.qmd").read_text()
    blocks = re.findall(r"```python\n(.*?)\n```", source, flags=re.S)
    prototype = types.ModuleType("tutorial_backend_prototype")
    monkeypatch.setitem(sys.modules, prototype.__name__, prototype)
    exec(compile(max(blocks, key=len), str(CONTENT / "06_backend.qmd"), "exec"), prototype.__dict__)
    with TestClient(prototype.app) as client:
        created = client.post("/carousels", json={
            "name": "Three offers", "total_alternatives": 3, "visible_count": 2,
        }).json()
        cid = created["carousel_id"]
        before = client.get(f"/carousels/{cid}").json()
        invalid = client.post(f"/carousels/{cid}/feedback", json={"clicked_alt_id": 999})
        assert invalid.status_code == 400
        assert client.get(f"/carousels/{cid}").json() == before
        displayed = client.get(f"/carousels/{cid}/display").json()
        assert client.post(f"/carousels/{cid}/feedback", json={"clicked_alt_id": displayed[0]["alt_id"]}).status_code == 200
        assert client.post(f"/carousels/{cid}/feedback", json={"clicked_alt_id": None}).status_code == 200
        analytics = client.get(f"/carousels/{cid}/analytics").json()
        assert analytics["total_clicks"] == 1
        assert analytics["total_impressions"] == 4
        assert analytics["average_reward"] == 0.5


def test_plain_python_worked_example(capsys):
    source = (CONTENT / "08_worked_example.qmd").read_text()
    code = re.search(r"```python\n(.*?)\n```", source, flags=re.S).group(1)
    exec(compile(code, "three_offers.py", "exec"), {})
    assert capsys.readouterr().out == "Offer 1: 0.667\nOffer 2: 0.333\nOffer 3: 0.500\n"
    exec(compile(code.replace("clicked = 1", "clicked = None"), "three_offers.py", "exec"), {})
    assert capsys.readouterr().out == "Offer 1: 0.333\nOffer 2: 0.333\nOffer 3: 0.500\n"
