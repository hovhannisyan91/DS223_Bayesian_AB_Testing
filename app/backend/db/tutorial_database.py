"""A separate SQLite database for practicing with dummy items.

The file is created only when a database tutorial endpoint is called.
These tables and sessions are independent of the carousel database.
"""

from pathlib import Path

from sqlalchemy import Column, Float, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

database_file = Path(__file__).resolve().parents[1] / "tutorial.db"
engine = create_engine(
    f"sqlite:///{database_file}", connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


class TutorialItem(Base):
    """One dummy item stored in tutorial.db."""

    __tablename__ = "tutorial_items"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    price = Column(Float, nullable=False)


def get_tutorial_db():
    """Create the practice table if needed, then open and close a session.

    This small lesson checks for the table on each database request so that
    the request-only examples need no database initialization at startup.
    """
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        yield db
