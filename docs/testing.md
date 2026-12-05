# Testing and limits

## Verified on December 3, 2026

- Python 3.14.2 in local environments; Python 3.14.10 in the three application images.
- 27 automated checks passed with the live API concurrency check enabled.
- The frontend image passed creation, click/no-click, analytics, reset and deletion checks against FastAPI and PostgreSQL.
- Feedback and counters survived PostgreSQL and backend restarts.
- MkDocs built in strict mode; Quarto rendered all nine lessons. Rendered local file references were checked.

Verification used a separate Compose project and database. Existing product data
was not migrated or changed. Optional pgAdmin was not part of this check.

## Repeat the automated checks

With Python 3.14, install the root development dependencies and run:

```bash
uv sync --locked
uv run pytest -q
uv run mkdocs build --strict
uv run --project tutorial quarto render tutorial
```

Tests use fresh SQLite databases and dependency overrides; they never load
`app/.env` or connect to your product database.

The suite checks the complete API lifecycle, validation errors without partial
writes, duplicate rounds, seed reruns preserving observations, refusal of legacy
schemas, Streamlit page actions and error messages, executable docstring
examples, and the standalone tutorial examples.

## Check the running PostgreSQL stack

From `app/`, run `docker compose up`. Use `docker compose ps -a` in a second
terminal to inspect the services. ETL should exit 0; PostgreSQL and the API should be
healthy. The API liveness endpoint alone does not check database connectivity.

From the repository root, with the Python dependencies installed:

```bash
uv run python examples/carousel_walkthrough.py
```

This creates a temporary project, verifies one click and one no-click round
against the running API, then deletes that project. Use `API_URL` for a
non-default server. Also try the [UI demo](demo.md), refresh in a fresh browser
session, and confirm saved observations remain.

To check two concurrent submissions of the same round against the running stack:

```bash
LIVE_API_URL=http://localhost:8000 uv run pytest tests/test_live_api.py -q
```

Expect one accepted request, one 409 response and exactly one saved event. This
test creates and deletes only its own project. It is skipped by default when
`LIVE_API_URL` is unset.

To exercise the Streamlit pages inside the actual frontend image, including its
HTTP calls to the backend and PostgreSQL, run from the repository root:

```bash
docker compose -f app/docker-compose.yaml exec -T frontend uv run python - < tests/check_container_ui.py
```

This checks creation, click/no-click feedback, analytics, reset and deletion.
It creates and cleans up its own project, preserving existing projects.

## Scope and limits

- This is a local teaching MVP without authentication or user isolation.
  All connected sessions see the same saved projects.
- Sampling is session-local. API validation checks the submitted display's
  membership and size; it does not prove that a user saw those offers.
- PostgreSQL row locks serialize feedback for a carousel. A stale client gets
  409 and must reload. SQLite unit tests do not verify PostgreSQL lock behavior.
- A displayed, unclicked option is modeled as a failure. Position effects and
  unobserved user attention are outside this model.
- The champion is the current highest posterior mean, not a significance test.
- Manual maintenance PUT requests can edit counts without rebuilding history;
  use feedback endpoints for normal interactions.
- Initialization detects missing columns in conflicting legacy tables. It
  does not migrate old schemas or add constraints to pre-existing tables.
- Browser refresh and container restart preserve observations in
  `app/postgres_data/`. Deleting that folder deletes the stored database.

The existing reset scripts remove the local data folders; avoid them when
preserving data. Normal `docker compose down` keeps both `app/postgres_data/`
and `app/pgadmin_data/`.
