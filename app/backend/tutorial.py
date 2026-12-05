"""Run only the tutorial without starting the product's PostgreSQL connection.

From app/backend:
    uv run uvicorn tutorial:app --reload
"""

from fastapi import FastAPI

from routes.tutorial import router

app = FastAPI(title="Simple requests and database tutorial")
app.include_router(router)
