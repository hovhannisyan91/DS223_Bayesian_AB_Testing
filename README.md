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
# Create app/.env using the suggested values in app/.env.example.
cd app
docker compose up
```

Open:

- Application: <http://localhost:8501>
- API playground: <http://localhost:8000/docs>
- Liveness check: <http://localhost:8000/health>
- pgAdmin: <http://localhost:5050>

This builds the application images and starts PostgreSQL, pgAdmin, the backend
(including the tutorial routes) and Streamlit. ETL seeds the data once and exits
with code 0. The backend waits for ETL; Streamlit waits for the backend.
Docker Compose groups these services under the project name `ds223-bandits`.

Keep the terminal open while using the app. To run in the background instead:

```bash
docker compose up -d
```

To stop the stack, run `docker compose down` from `app/`.

You can also use these shortcuts from `app/`:

| Command | Action |
|---|---|
| `make up` | Start the stack |
| `make up-b` | Build images and start the stack |
| `make up-d` | Start in the background |
| `make down` | Stop and remove containers |
| `make down-v` | Stop and remove containers and Docker volumes |
| `make reset` | Stop the stack and delete the local PostgreSQL and pgAdmin data folders |
| `make logs` | Follow service logs |
| `make ps` | Show service status |

`make down-v` keeps the local data folders because they are bind mounts.
Use `make reset` only when you want to delete that data.

Suggested `app/.env` values (choose your own passwords):

```dotenv
DB_USER=bandit
DB_PASSWORD=change_this_local_password
DB_NAME=bandit_db
DB_PORT=5432
BACKEND_PORT=8000
FRONTEND_PORT=8501
PGADMIN_EMAIL=student@example.com
PGADMIN_PASSWORD=change_this_pgadmin_password
PGADMIN_PORT=5050
```

Compose reads these variables directly, without fallback values. The port
variables control host ports; container ports stay 5432, 8000, 8501 and 80.
Use URL-safe letters and numbers for the database password in this example.

On **Create Carousels**, choose **Create three-offer example**, open
**Interaction**, and click **Alternative 1**. On **Analytics**, its posterior
mean is 2/3; the other displayed option is 1/3; the hidden option is still 1/2.
Subsequent displays are randomized.

In pgAdmin, register PostgreSQL with host `db`, port `5432`,
and the database credentials from your local environment file.

## Local development and checks

Install `uv` once, then sync and run checks from the repository root. `uv`
installs Python 3.14 if needed:

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
uv sync --locked
uv run pytest -q
uv run mkdocs build --strict
uv run mkdocs serve
```

Compose supplies the frontend's `API_URL=http://backend:8000`.
See [the runnable example](examples/carousel_walkthrough.py):

```bash
uv run python examples/carousel_walkthrough.py
```

It creates a temporary project, checks one click and one no-click round, and
deletes only that project.

## Documentation and tutorial

The backend tutorial starts with the stack. Open <http://localhost:8000/docs>
and expand **tutorial**. Start with the
request-only examples, then try `/tutorial/db/items` with its separate SQLite
`tutorial.db`. See [the backend lesson](docs/backend_tutorial.md).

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

The API and ETL keep separate copies of the same UUID-based tables in
`app/backend/db/models.py` and `app/etl/Database/models.py`. Each service runs
from its own directory and uses short imports such as `from db.models import
Carousel` or `from Database.models import Carousel`.

For this small teaching project, keeping those copies is the simplest option.
When changing tables, update both copies of `models.py`, `database.py` and
`schemas.py` together, then run the tests. The ETL check creates tables with the
ETL definitions and reads seeded data through the backend definitions. If the
project grows, a small shared database package would reduce the maintenance.

Dependencies live in `pyproject.toml` files; `uv.lock` files record resolved
versions. The root project supplies the combined development environment;
each service has its own smaller environment for local runs and Docker.
Keep dependency changes consistent between the root and affected service,
then run `uv lock` in each changed project and commit its lockfile.

Docker stores PostgreSQL files in `app/postgres_data/` and pgAdmin files in
`app/pgadmin_data/`. These folders appear automatically when the stack starts,
so you can show students the files on your computer. Both folders are ignored
by Git. `docker compose down` keeps them and their data.

The sampled display is session-local and may change when a new browser session
opens; saved observations remain in PostgreSQL.

The previous integer-ID ETL schema is a separate exercise in the tutorial.
Startup rejects conflicting legacy tables; it does not migrate them. Keep the
data folders when you want to preserve observations, and back up old data before
planning a migration.

This is a teaching MVP without authentication or user isolation. Sampling and
charts run in Streamlit; validated feedback and persistence run in FastAPI.
`app/ds/` contains a standalone arithmetic example, not a deployed model service.
Run `uv run --directory app/ds python main.py` to see the three posterior means without any services.
