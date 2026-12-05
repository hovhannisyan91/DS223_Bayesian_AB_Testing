# Seed-data job

ETL keeps its own database code in `Database/`. Keep its table definitions in
sync with `../backend/db/`; the services use the same database schema.
Install `uv`, set `DATABASE_URL` and run from this directory:

```bash
uv sync --locked
uv run python etl.py
```

One three-offer example is inserted from `data/*.csv`. Existing UUIDs are
skipped so reruns preserve observations. Initialization refuses conflicting
legacy tables and never deletes data. `etl.py` initializes tables before loading
data. Compose runs it automatically; `uv run python create_tables.py` can also
initialize tables separately.
