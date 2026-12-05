# ETL reference

ETL is a one-shot seed job. It initializes the product tables and
loads one three-offer example from CSV. It uses the same `DATABASE_URL` and
table structure as the backend, with its own copy of the database code.

From the repository root, with dependencies installed and a database configured:

```bash
uv run --directory app/etl python etl.py
```

The first seed run inserts one carousel. Later runs skip its UUID and preserve
its titles, observations and history. All CSV records are validated before the
transaction writes data.

Compose runs ETL after PostgreSQL is healthy and before starting FastAPI.
The legacy normalized schema remains an independent tutorial exercise, not
a second product schema.

## Seed loader

::: etl

## Table initialization

::: create_tables

## ETL database code

::: Database.database

::: Database.models
