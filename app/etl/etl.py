"""Load a small, repeatable example into the same schema used by FastAPI.

Run from app/etl to initialize tables and load the seed data:
    uv run python etl.py

Existing seed UUIDs are skipped, so rerunning ETL never resets observations or
overwrites titles edited by a user. CSV files are validated before any writes.
"""

import csv
from collections import defaultdict
from pathlib import Path
from uuid import UUID
from sqlalchemy.orm import Session, sessionmaker

from Database.database import SessionLocal, initialize_database
from Database.models import Alternative, Carousel
from Database.schemas import AlternativeBase, CarouselCreate

DATA_DIR = Path(__file__).resolve().parent / "data"


def _read_csv(path: Path) -> list[dict]:
    """Read UTF-8 records, ignoring comment lines beginning with #."""
    with path.open(encoding="utf-8", newline="") as source:
        return list(csv.DictReader(line for line in source if not line.startswith("#")))


def load_seed_data(session_factory: sessionmaker[Session] = SessionLocal, data_dir: Path = DATA_DIR) -> int:
    """Insert missing seed projects in one transaction and return their count.

    Args:
        session_factory: SQLAlchemy sessionmaker bound to the target database.
        data_dir: Folder containing carousels.csv and alternatives.csv.

    Returns:
        Number of newly inserted projects; a repeated run returns zero.

    Raises:
        ValueError: Duplicate UUIDs, incomplete alternatives or invalid counters.
        FileNotFoundError: A required CSV file is absent.

    Example:
        A fresh database receives one three-offer carousel. Running this
        function a second time leaves its statistics and history untouched.
    """
    projects = _read_csv(data_dir / "carousels.csv")
    alternatives = defaultdict(list)
    for row in _read_csv(data_dir / "alternatives.csv"):
        cid = UUID(row.pop("carousel_id"))
        for key in ("alt_id", "alpha", "beta", "impressions", "clicks"):
            row[key] = int(row[key])
        alternatives[cid].append(AlternativeBase.model_validate(row))
    validated = []
    seen = set()
    for row in projects:
        cid = UUID(row.pop("id"))
        if cid in seen:
            raise ValueError("Seed carousel UUIDs must be unique")
        seen.add(cid)
        settings = CarouselCreate(
            name=row["name"], total_alternatives=int(row["total_alternatives"]),
            visible_count=int(row["visible_count"]),
        )
        options = alternatives[cid]
        if sorted(option.alt_id for option in options) != list(range(1, settings.total_alternatives + 1)):
            raise ValueError("Seed alternatives must cover IDs 1 through total_alternatives exactly once")
        if any(option.impressions or option.clicks for option in options):
            raise ValueError("Seed data must start with zero observations")
        validated.append((cid, settings, options))
    if set(alternatives) - seen:
        raise ValueError("Seed alternatives reference an unknown carousel")
    inserted = 0
    with session_factory.begin() as session:
        for cid, settings, options in validated:
            if session.get(Carousel, cid) is not None:
                continue
            project = Carousel(id=cid, **settings.model_dump())
            project.alternatives = [Alternative(**option.model_dump()) for option in options]
            session.add(project)
            inserted += 1
    return inserted


if __name__ == "__main__":
    initialize_database()
    print(f"Inserted {load_seed_data()} example carousel(s).")
