"""Compatibility imports for the shared product database configuration.

New code should import app.backend.db.database directly. Importing this module
does not create tables, read private .env files or connect to PostgreSQL.
"""

from app.backend.db.database import Base, DATABASE_URL, SessionLocal, engine, get_db, initialize_database

__all__ = ["Base", "DATABASE_URL", "SessionLocal", "engine", "get_db", "initialize_database"]
