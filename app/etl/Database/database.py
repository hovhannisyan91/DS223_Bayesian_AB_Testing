"""Engine and sessions for ETL; keep the backend copy in sync.

Set DATABASE_URL before starting. Docker uses host "db"; local processes use
"localhost". Importing this module does not connect to the database.
"""

import os
from collections.abc import Generator

from sqlalchemy import create_engine, inspect
from sqlalchemy.engine import Engine, make_url
from sqlalchemy.orm import Session, declarative_base, sessionmaker

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg2://user:password@localhost/bandit_db")
# Keep the bundled driver explicit across SQLAlchemy 2.0 and 2.1 defaults.
_url = make_url(DATABASE_URL)
if _url.drivername == "postgresql":
    _url = _url.set(drivername="postgresql+psycopg2")
engine = create_engine(_url, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def initialize_database(bind: Engine = engine) -> None:
    """Create missing tables, refusing a conflicting legacy schema.

    Args:
        bind: Database engine. Tests pass an isolated database engine.

    Raises:
        RuntimeError: Existing tables lack columns required by the product.

    Notes:
        This is initialization, not a migration. Back up legacy data and use
        a new database or plan a migration. This function never drops tables.
    """
    from Database import models  # Register the tables before creating them.

    inspector = inspect(bind)
    for table in Base.metadata.sorted_tables:
        if inspector.has_table(table.name):
            actual = {column["name"] for column in inspector.get_columns(table.name)}
            missing = set(table.columns.keys()) - actual
            if missing:
                raise RuntimeError(
                    f"Incompatible table {table.name!r}; missing columns: {sorted(missing)}. "
                    "Use a new database or migrate the legacy ETL schema after a backup."
                )
    Base.metadata.create_all(bind=bind)


def get_db() -> Generator[Session, None, None]:
    """Yield a session for one request and close it afterward.

    CRUD functions commit successful writes. Closing the session rolls back
    uncommitted work, including changes from a failed request.
    """
    with SessionLocal() as db:
        yield db
