"""Service identity and a lightweight process-liveness check."""

from fastapi import APIRouter


router = APIRouter(tags=["system"])


@router.get("/")
def read_root():
    """Identify the API when a browser visits its root URL."""
    return {"message": "Bandit Backend API"}


@router.get("/health")
def health_check():
    """Report process liveness without querying the database."""
    return {"status": "ok"}
