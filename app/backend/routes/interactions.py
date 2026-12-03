"""Feedback endpoint; clients submit observations rather than new counters."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..db import crud, schemas
from ..db.database import get_db


router = APIRouter(prefix="/interactions", tags=["interactions"])


@router.post("", response_model=schemas.Interaction)
def create_interaction(
    interaction: schemas.InteractionCreate,
    db: Session = Depends(get_db),
):
    """Save a round and update statistics, returning 404, 409 or 422 on failure.

    Repeated/stale rounds return 409. Invalid display IDs/counts return 422.
    Rejected requests do not change counters or interaction history.
    """
    try:
        event = crud.create_interaction(db, interaction)
    except crud.StaleRound as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except crud.InvalidFeedback as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    if event is None:
        raise HTTPException(status_code=404, detail="Carousel not found")
    return event
