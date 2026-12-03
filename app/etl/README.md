# Seed-data job

ETL and FastAPI share the models in `app/backend/db/models.py`.
Set `DATABASE_URL` and run from the repository root:

```bash
python -m app.etl.create_tables
python -m app.etl.etl
```

One three-offer example is inserted from `data/*.csv`. Existing UUIDs are
skipped so reruns preserve observations. Initialization refuses conflicting
legacy tables and never deletes data. Compose handles these steps automatically.
