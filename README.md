# Bayesian Carousel Bandits

A small data product for learning how marketing offers can be selected with
Thompson sampling and improved using click feedback.

The product connects **Streamlit → FastAPI → PostgreSQL**. A one-shot ETL service
loads a three-offer example. MkDocs documents the product and its Python
docstrings; the independent Quarto tutorial teaches the development process.

All project Python environments target **Python 3.14**: backend, frontend, ETL,
the standalone data science example, and tutorial tooling. Docker images,
project metadata, interpreter files, lockfiles and CI use the same minor version.

## Run the product

Install and start Docker Desktop. From the repository root:

```bash
# On a fresh clone only; keep an existing .env if you already have one.
cp app/.env.example app/.env
# Edit app/.env and choose local database credentials.
cd app
docker compose up --build -d
docker compose ps -a
```

Open:

- Application: <http://localhost:8501>
- API playground: <http://localhost:8000/docs>
- Liveness check: <http://localhost:8000/health>

ETL should finish with exit code 0. It is a job, so it does not remain running.
The backend waits for ETL; Streamlit waits for the backend.
Docker Compose groups these services under the project name `ds223-bandits`.

On **Create Carousels**, choose **Create three-offer example**, open
**Interaction**, and click **Alternative 1**. On **Analytics**, its posterior
mean is 2/3; the other displayed option is 1/3; the hidden option is still 1/2.
Subsequent displays are randomized.

Optional pgAdmin:

```bash
docker compose --profile tools up -d pgadmin
```

Open <http://localhost:5050>. Register PostgreSQL with host `db`, port `5432`,
and the database credentials from your local environment file.

## Local development and checks

Use Python 3.14. From the repository root:

```bash
uv venv --python 3.14
uv pip install -r requirements-dev.txt
source .venv/bin/activate
python -m pytest -q
mkdocs build --strict
mkdocs serve
```

To run the Python services outside Docker, set `DATABASE_URL` to your PostgreSQL
database using host `localhost`, then run these commands from the root:

```bash
python -m app.etl.create_tables
python -m app.etl.etl
uvicorn app.backend.main:app --reload
# In a second terminal with the same environment:
streamlit run app/front/main.py
```

The frontend defaults to `API_URL=http://localhost:8000`. Compose supplies
`http://backend:8000`. See [the runnable example](examples/carousel_walkthrough.py):

```bash
python examples/carousel_walkthrough.py
```

It creates a temporary project, checks one click and one no-click round, and
deletes only that project.

## Documentation and tutorial

```bash
# Build the independent tutorial without starting a preview server:
uv run --project tutorial quarto render tutorial
# Or preview the tutorial:
bash tutorial/render.sh
```

- Product reference: [docs/](docs/index.md)
- Worked example: [docs/examples.md](docs/examples.md)
- Checks and limits: [docs/testing.md](docs/testing.md)
- Tutorial sources: [tutorial/](tutorial/index.qmd)

## Data and scope

The API and ETL share UUID-based models in `app/backend/db/models.py`.
Observations survive browser refreshes and container restarts through a named
PostgreSQL volume. The sampled display is session-local and may change when
a new browser session opens.

The previous integer-ID ETL schema is a separate exercise in the tutorial.
Startup rejects conflicting legacy tables; it does not migrate them. Compose
now uses named volumes and leaves old `app/postgres_data/` and
`app/pgadmin_data/` directories untouched. Back up old data before planning
a migration. Avoid `docker compose down -v` when you want to keep observations.

This is a teaching MVP without authentication or user isolation. Sampling and
charts run in Streamlit; validated feedback and persistence run in FastAPI.
`app/ds/` contains a standalone arithmetic example, not a deployed model service.
Run `python -m app.ds.main` to see the three posterior means without any services.
