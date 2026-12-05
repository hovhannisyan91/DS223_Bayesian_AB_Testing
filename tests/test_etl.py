"""Seed loading must be repeatable and must never erase user observations."""

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from Database.database import initialize_database as initialize_etl_database
from db.database import initialize_database
from db.models import Carousel
from etl import load_seed_data


def test_seed_uses_product_schema_and_preserves_feedback():
    engine = create_engine("sqlite://")
    initialize_etl_database(engine)
    initialize_database(engine)
    sessions = sessionmaker(bind=engine)
    assert load_seed_data(sessions) == 1
    with sessions.begin() as db:
        project = db.query(Carousel).one()
        assert len(project.alternatives) == 3
        project.alternatives[0].alpha = 2
        project.alternatives[0].impressions = project.alternatives[0].clicks = 1
        project.round_number = 2
    assert load_seed_data(sessions) == 0
    with sessions() as db:
        project = db.query(Carousel).one()
        assert project.round_number == 2
        assert project.alternatives[0].alpha == 2
    engine.dispose()


def test_initialization_refuses_legacy_schema_without_changing_it():
    import pytest

    engine = create_engine("sqlite://")
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE carousels (carousel_id INTEGER PRIMARY KEY, name TEXT)"))
        connection.execute(text("INSERT INTO carousels VALUES (1, 'Keep me')"))
    with pytest.raises(RuntimeError, match="Incompatible table"):
        initialize_database(engine)
    with engine.connect() as connection:
        assert connection.execute(text("SELECT name FROM carousels")).scalar() == "Keep me"
    engine.dispose()
