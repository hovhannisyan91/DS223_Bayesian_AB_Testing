"""Database operations for the carousel lifecycle.

The frontend submits a displayed set and a click. The backend updates counts,
history and the next round in one transaction. PostgreSQL row locks serialize
writes to the same carousel.
"""

from uuid import UUID
from sqlalchemy.orm import Session
from . import models, schemas


class InvalidFeedback(ValueError):
    """A display or manual update violates the carousel's product rules."""


class StaleRound(ValueError):
    """The submitted round is already complete or is not current."""


def get_carousels(db: Session) -> list[models.Carousel]:
    """Return projects in creation order, including alternatives and history."""
    return db.query(models.Carousel).order_by(models.Carousel.created_at, models.Carousel.id).all()


def get_carousel(db: Session, carousel_id: UUID) -> models.Carousel | None:
    """Return the project identified by a UUID, or None if absent."""
    return db.get(models.Carousel, carousel_id)


def _lock_carousel(db: Session, carousel_id: UUID) -> models.Carousel | None:
    """Lock a parent row before changing its counts, history or children."""
    return db.query(models.Carousel).filter(models.Carousel.id == carousel_id).with_for_update().first()


def create_carousel(db: Session, carousel: schemas.CarouselCreate) -> models.Carousel:
    """Save settings and numbered alternatives together with Beta(1, 1) priors.

    Args:
        db: Request-scoped database session.
        carousel: Validated name, total alternatives and visible slot count.

    Returns:
        Stored project with a generated UUID and alternatives numbered 1 to N.
    """
    project = models.Carousel(**carousel.model_dump())
    project.alternatives = [
        models.Alternative(alt_id=i, title=f"Alternative {i}")
        for i in range(1, carousel.total_alternatives + 1)
    ]
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def update_carousel(db: Session, carousel_id: UUID, carousel_update: schemas.CarouselUpdate) -> models.Carousel | None:
    """Apply a manual update, or return None for a missing UUID.

    Raises:
        InvalidFeedback: An alternative does not belong to this carousel.

    Notes:
        This maintenance operation does not generate interaction history.
        Submit user feedback through create_interaction instead.
    """
    project = _lock_carousel(db, carousel_id)
    if project is None:
        return None
    alternatives = {alt.alt_id: alt for alt in project.alternatives}
    updates = carousel_update.alternatives or []
    if any(update.alt_id not in alternatives for update in updates):
        raise InvalidFeedback("Alternative does not belong to this carousel")
    if carousel_update.round_number is not None:
        project.round_number = carousel_update.round_number
    for update in updates:
        for key, value in update.model_dump(exclude={"alt_id"}).items():
            setattr(alternatives[update.alt_id], key, value)
    db.commit()
    db.refresh(project)
    return project


def create_interaction(db: Session, interaction: schemas.InteractionCreate) -> models.Interaction | None:
    """Save feedback and update posterior counts atomically.

    Every displayed option gains an impression. A clicked option gains one click
    and one alpha; every other displayed option gains one beta. Hidden options
    stay unchanged. The next round advances only on success.

    Args:
        db: Request session; PostgreSQL locks the carousel until commit.
        interaction: UUID, current round, displayed IDs and click/no-click.

    Returns:
        Saved event, or None if the carousel is missing.

    Raises:
        InvalidFeedback: Display count or IDs do not match the carousel.
        StaleRound: The supplied round is not the project's current round.

    Example:
        Display [1, 2] and click 1 in round 1. Their posteriors become
        Beta(2, 1) and Beta(1, 2), with means 2/3 and 1/3 respectively.
    """
    project = _lock_carousel(db, interaction.carousel_id)
    if project is None:
        return None
    if interaction.round != project.round_number:
        raise StaleRound("Round is no longer current; reload the carousel before submitting feedback")
    alternatives = {alt.alt_id: alt for alt in project.alternatives}
    if len(interaction.displayed) != project.visible_count or not set(interaction.displayed) <= alternatives.keys():
        raise InvalidFeedback("Display must contain visible_count distinct alternatives belonging to this carousel")
    for alt_id in interaction.displayed:
        alternative = alternatives[alt_id]
        alternative.impressions += 1
        if alt_id == interaction.clicked:
            alternative.clicks += 1
            alternative.alpha += 1
        else:
            alternative.beta += 1
    event = models.Interaction(**interaction.model_dump())
    db.add(event)
    project.round_number += 1
    db.commit()
    db.refresh(event)
    return event


def reset_carousel(db: Session, carousel_id: UUID) -> models.Carousel | None:
    """Clear feedback and restore priors, preserving settings, titles and UUID."""
    project = _lock_carousel(db, carousel_id)
    if project is not None:
        project.round_number = 1
        for alt in project.alternatives:
            alt.alpha = alt.beta = 1
            alt.impressions = alt.clicks = 0
        project.interactions.clear()
        db.commit()
        db.refresh(project)
    return project


def delete_carousel(db: Session, carousel_id: UUID) -> models.Carousel | None:
    """Delete the project and its children; return None if already absent."""
    project = _lock_carousel(db, carousel_id)
    if project is not None:
        db.delete(project)
        db.commit()
    return project
