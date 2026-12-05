"""Request-only lessons need no database; database lessons use isolated dummy rows."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, inspect
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from db import database, tutorial_database
from db.tutorial_database import Base, get_tutorial_db
from main import create_app
from tutorial import app as tutorial_app


def test_request_examples_work_without_any_database(monkeypatch):
    def no_connection(*args, **kwargs):
        raise AssertionError("Request-only examples must not connect to a database")

    monkeypatch.setattr(database.engine, "connect", no_connection)
    monkeypatch.setattr(tutorial_database.engine, "connect", no_connection)

    with TestClient(tutorial_app) as client:
        assert client.get("/tutorial?name=Anna").json() == {"message": "Hello, Anna!"}
        example = client.get("/tutorial/items/7").json()
        assert example == {"id": 7, "name": "Example item", "price": 10.0}
        body = {"name": "Notebook", "price": 3.5}
        assert client.post("/tutorial/items", json=body).json() == {"method": "POST", "item": body}
        assert client.put("/tutorial/items/7", json=body).json() == {
            "method": "PUT", "id": 7, "item": body,
        }
        assert client.request("PATCH", "/tutorial/items/7", json={"price": 0}).status_code == 405
        # Echoing POST/PUT does not change the fixed GET example.
        assert client.get("/tutorial/items/7").json() == example
        assert client.put("/tutorial/items/7", json={"price": 2}).status_code == 422
        assert client.get("/docs").status_code == 200
        paths = client.get("/openapi.json").json()["paths"]
        assert all("patch" not in methods for methods in paths.values())


def test_tutorial_file_is_created_lazily_and_saved_rows_survive_new_sessions(tmp_path, monkeypatch):
    path = tmp_path / "tutorial.db"
    engine = create_engine(
        f"sqlite:///{path}", connect_args={"check_same_thread": False}
    )
    monkeypatch.setattr(tutorial_database, "engine", engine)
    monkeypatch.setattr(tutorial_database, "SessionLocal", sessionmaker(bind=engine))

    try:
        with TestClient(tutorial_app) as client:
            assert not path.exists()
            assert client.get("/tutorial").status_code == 200
            assert not path.exists()
            assert client.get("/tutorial/db/items").json() == []
            assert path.exists()
            saved = client.post("/tutorial/db/items", json={"name": "Notebook", "price": 3.5}).json()

        with TestClient(tutorial_app) as client:
            assert client.get(f"/tutorial/db/items/{saved['id']}").json() == saved
        assert inspect(engine).get_table_names() == ["tutorial_items"]
    finally:
        engine.dispose()


@pytest.fixture
def tutorial_client():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    assert inspect(engine).get_table_names() == ["tutorial_items"]
    sessions = sessionmaker(bind=engine)

    def override_db():
        with sessions() as db:
            yield db

    # Exercise the router through the product app too, without its database.
    application = create_app(initialize_database=False)
    application.dependency_overrides[get_tutorial_db] = override_db
    with TestClient(application) as client:
        yield client
    engine.dispose()


def test_tutorial_database_lifecycle(tutorial_client):
    client = tutorial_client
    assert client.get("/tutorial").status_code == 200
    assert client.get("/tutorial/db/items").json() == []

    response = client.post("/tutorial/db/items", json={"name": "Notebook", "price": 3.5})
    assert response.status_code == 201
    item = response.json()
    path = f"/tutorial/db/items/{item['id']}"
    assert client.get(path).json() == item
    assert client.get("/tutorial/db/items").json() == [item]

    updated = client.put(path, json={"name": "Notebook", "price": 0}).json()
    assert updated == {"id": item["id"], "name": "Notebook", "price": 0.0}
    assert client.get(path).json() == updated
    assert client.put(path, json={"price": 5}).status_code == 422
    assert client.put(path, json={"name": "Notebook", "price": -1}).status_code == 422
    assert client.post("/tutorial/db/items", json={"name": "", "price": 1}).status_code == 422
    assert client.get(path).json() == updated

    assert client.request("PATCH", path, json={"price": 2}).status_code == 405
    assert client.get(path).json() == updated
    paths = client.get("/openapi.json").json()["paths"]
    assert all("patch" not in methods for methods in paths.values())
    replaced = {"id": item["id"], "name": "Pen", "price": 1.5}
    assert client.put(path, json={"name": "Pen", "price": 1.5}).json() == replaced
    assert client.get(path).json() == replaced
    assert client.delete(path).status_code == 200
    assert client.get(path).status_code == 404
    assert client.get("/tutorial/db/items").json() == []


@pytest.mark.parametrize("method, body", [
    ("GET", None), ("PUT", {"name": "Missing", "price": 1}),
    ("DELETE", None),
])
def test_missing_tutorial_item_returns_404(tutorial_client, method, body):
    kwargs = {} if body is None else {"json": body}
    response = tutorial_client.request(method, "/tutorial/db/items/999", **kwargs)
    assert response.status_code == 404
    assert response.json()["detail"] == "Tutorial item not found"
