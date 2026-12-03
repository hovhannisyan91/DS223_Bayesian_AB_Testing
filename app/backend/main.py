"""FastAPI entry point; importing it never connects to a database.

Run ``uvicorn app.backend.main:app`` from the repository root. Missing tables
are initialized at startup; conflicting legacy tables are never overwritten.
"""

from contextlib import asynccontextmanager

from fastapi import FastAPI

from .db.database import initialize_database as initialize_tables
from .routes import carousels_router, interactions_router, system_router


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
    return app


app = create_app()
