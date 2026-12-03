# Bayesian Carousel Bandits

This teaching product selects a small set of marketing offers, records a click
or no-click, and updates estimates of each offer's click probability.

| Component | Responsibility |
|---|---|
| Streamlit | Project pages, Thompson sampling, charts and the current display |
| FastAPI | Input validation, atomic feedback updates and saved project access |
| PostgreSQL | Project settings, alternatives, counters and interaction history |
| ETL | Initialize the shared schema and insert missing example data |
| MkDocs | Product guide and reference generated from Python docstrings |
| Quarto | Independent lessons about building a data product |

## Start locally

From a fresh clone, copy `app/.env.example` to `app/.env`, edit the local
credentials, and start Docker Desktop. Keep an existing environment file.

```bash
cd app
docker compose up --build -d
docker compose ps -a
```

Open the [application](http://localhost:8501) or
[API playground](http://localhost:8000/docs). ETL exits successfully after seeding;
the API and frontend remain running.

Try [the three-offer example](examples.md), then use the
[demo checklist](demo.md). See [testing and known limits](testing.md) for checks
and reproducible commands.

The [independent Quarto tutorial](https://hovhannisyan91.github.io/DS223_Bayesian_AB_Testing/tutorial/)
starts with the user problem and teaches each component separately.

## Data behavior

Creating a project saves its settings and alternatives together. Completing a
round saves its event, all displayed counters and the next round together.
Refreshing the browser reloads saved projects. Resampling alone changes no
counters. Reset clears observations but keeps settings and titles; Delete removes
the selected project and its children.

ETL and API use the same UUID schema. Existing integer-ID teaching databases need
a separate database or an explicit migration; initialization never drops them.
