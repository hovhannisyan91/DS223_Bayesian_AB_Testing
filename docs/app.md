# Streamlit reference

The three pages create projects, collect feedback and explain the results.
`api_client` talks to FastAPI with a timeout. `bandit_utils` converts responses
to tables, selects the current display and prepares charts.

Saved state is reloaded on each page rerun. The current sampled display stays
in the browser session while its round is current. A new browser session may
sample a new display, while saved observations remain.

Start from the repository root with `uv run --directory app/front streamlit run main.py`. Set
`API_URL` for your backend; the local default is `http://localhost:8000`.

## HTTP client

::: app.front.api_client

## Shared helpers

::: app.front.bandit_utils

## Entry point

::: app.front.main

## Pages

::: app.front.pages.Create_Carousels

::: app.front.pages.Interaction

::: app.front.pages.Analytics

## Standalone arithmetic example

Run `uv run --directory app/ds python main.py` without starting any services. Its docstring examples
are also executed by pytest.

::: app.ds.main
