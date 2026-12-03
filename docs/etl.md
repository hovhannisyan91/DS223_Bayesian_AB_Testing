# ETL reference

ETL is a one-shot seed job. It initializes the canonical product tables and
loads one three-offer example from CSV. It uses the same `DATABASE_URL` and
SQLAlchemy models as the backend.

From the repository root, with dependencies installed and a database configured:

```bash
python -m app.etl.create_tables
python -m app.etl.etl
```

The first seed run inserts one carousel. Later runs skip its UUID and preserve
its titles, observations and history. All CSV records are validated before the
transaction writes data.

Compose runs ETL after PostgreSQL is healthy and before starting FastAPI.
The legacy normalized schema remains an independent tutorial exercise, not
a second product schema.

## Seed loader

::: app.etl.etl

## Table initialization

::: app.etl.create_tables

## Compatibility imports

::: app.etl.Database.database

::: app.etl.Database.models
