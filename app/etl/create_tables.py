"""Initialize product tables without deleting or migrating existing data.

Run from app/etl:
    uv run python create_tables.py
"""

from Database.database import initialize_database


def main() -> None:
    """Create missing canonical tables, rejecting a conflicting legacy schema."""
    initialize_database()


if __name__ == "__main__":
    main()
