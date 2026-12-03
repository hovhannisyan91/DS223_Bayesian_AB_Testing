"""Use a fresh database for every test; never load the application's .env file."""

import os

os.environ["DATABASE_URL"] = "sqlite://"

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.backend.db.database import Base, get_db
from app.backend.main import create_app


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)

    def override_db():
        with sessions() as session:
            yield session

    application = create_app(initialize_database=False)
    application.dependency_overrides[get_db] = override_db
    with TestClient(application) as test_client:
        yield test_client
    engine.dispose()
