"""Initialize product tables without deleting or migrating existing data.

Run from the repository root:
    python -m app.etl.create_tables
"""

from app.backend.db.database import initialize_database


def main() -> None:
    """Create missing canonical tables, rejecting a conflicting legacy schema."""
    initialize_database()


if __name__ == "__main__":
    main()
