"""Canonical tables reused by the API and ETL.

Carousel IDs are UUIDs. Alternative.id is a database row ID; Alternative.alt_id
is the one-based ID used in feedback within its carousel. Timestamps use UTC.
"""

from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, JSON, UniqueConstraint, Uuid
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime, timezone

from .database import Base


def _utc_now():
    """Return naive UTC to preserve the existing timestamp column convention."""
    return datetime.now(timezone.utc).replace(tzinfo=None)

class Carousel(Base):
    """One experiment, its display settings and next feedback round."""
    __tablename__ = "carousels"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    total_alternatives = Column(Integer, nullable=False)
    visible_count = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=_utc_now)
    round_number = Column(Integer, default=1)

    alternatives = relationship("Alternative", back_populates="carousel", cascade="all, delete-orphan", order_by="Alternative.alt_id")
    interactions = relationship("Interaction", back_populates="carousel", cascade="all, delete-orphan", order_by="Interaction.round")

class Alternative(Base):
    """A selectable offer with Beta posterior parameters and click counters."""
    __tablename__ = "alternatives"
    __table_args__ = (UniqueConstraint("carousel_id", "alt_id"),)

    id = Column(Integer, primary_key=True, index=True)
    carousel_id = Column(Uuid(as_uuid=True), ForeignKey("carousels.id"), nullable=False)
    alt_id = Column(Integer, nullable=False)  # Position within carousel
    title = Column(String, nullable=False)
    alpha = Column(Integer, default=1)
    beta = Column(Integer, default=1)
    impressions = Column(Integer, default=0)
    clicks = Column(Integer, default=0)

    carousel = relationship("Carousel", back_populates="alternatives")

class Interaction(Base):
    """One completed display with at most one click and reward zero or one."""
    __tablename__ = "interactions"
    __table_args__ = (UniqueConstraint("carousel_id", "round"),)

    id = Column(Integer, primary_key=True, index=True)
    carousel_id = Column(Uuid(as_uuid=True), ForeignKey("carousels.id"), nullable=False)
    round = Column(Integer, nullable=False)
    timestamp = Column(DateTime, default=_utc_now)
    displayed = Column(JSON, nullable=False)  # List of alt_ids displayed
    clicked = Column(Integer, nullable=True)  # alt_id clicked, or None
    reward = Column(Integer, nullable=False)  # 0 or 1

    carousel = relationship("Carousel", back_populates="interactions")
