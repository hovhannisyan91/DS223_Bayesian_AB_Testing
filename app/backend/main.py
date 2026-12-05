"""FastAPI entry point; importing it never connects to a database.

Run ``uv run uvicorn main:app`` from app/backend. Missing tables
are initialized at startup; conflicting legacy tables are never overwritten.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from db.database import initialize_database as initialize_tables
from routes.carousels import router as carousels_router
from routes.interactions import router as interactions_router
from routes.system import router as system_router
from routes.tutorial import router as tutorial_router


def create_app(initialize_database: bool = True) -> FastAPI:
    """Build the API and register routes.

    Args:
        initialize_database: Initialize tables at startup. Tests disable this
            and override the database dependency with an isolated database.

    Returns:
        Application exposing carousel, interaction and liveness endpoints.
    """
    @asynccontextmanager
    async def lifespan(application: FastAPI):
        if initialize_database:
            initialize_tables()
        yield

    app = FastAPI(title="Bandit Backend API", lifespan=lifespan)
    app.include_router(system_router)
    app.include_router(carousels_router)
    app.include_router(interactions_router)
    app.include_router(tutorial_router)
    return app


app = create_app()
