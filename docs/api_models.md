# Models and JSON contracts

The SQLAlchemy models describe stored rows. Pydantic schemas describe validated
HTTP bodies. Creating a Pydantic object does not save a database row.

A carousel has a full UUID under `id`. Each alternative also has a database
row `id` and a carousel-local `alt_id`. Use `alt_id` in displayed/clicked fields.

The API and ETL keep separate copies of these table definitions. Update both
copies when changing the schema. `create_all()` creates missing tables;
it does not migrate the older integer-ID exercise or add new constraints to
existing tables. The schema initializer detects missing required columns.

## Stored tables

::: db.models

## Request and response schemas

::: db.schemas
