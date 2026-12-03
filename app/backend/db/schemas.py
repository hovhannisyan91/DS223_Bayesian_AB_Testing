"""Validated JSON contracts, also displayed in FastAPI's /docs playground.

Create a carousel with {"name": "Three offers", "total_alternatives": 3,
"visible_count": 2}. Alternative IDs start at 1 within each carousel and are
different from database row IDs.
"""

from datetime import datetime
from typing import Annotated, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

PositiveInt = Annotated[int, Field(ge=1, strict=True)]
NonnegativeInt = Annotated[int, Field(ge=0, strict=True)]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=255)]


class AlternativeBase(BaseModel):
    """An option's title, Beta(1, 1) prior and observed feedback.

    Attributes:
        alt_id: One-based identifier scoped to a carousel.
        title: Human-readable label, such as "Free delivery".
        alpha: Prior success count plus clicks: 1 + clicks.
        beta: Prior failure count plus non-clicked impressions.
        impressions: Completed rounds displaying this option.
        clicks: Those rounds in which this option was clicked.
    """

    alt_id: PositiveInt
    title: Title
    alpha: PositiveInt = 1
    beta: PositiveInt = 1
    impressions: NonnegativeInt = 0
    clicks: NonnegativeInt = 0

    @model_validator(mode="after")
    def consistent_counts(self):
        """Require posterior counts to agree with observed impressions."""
        if (self.clicks > self.impressions or self.alpha != 1 + self.clicks
                or self.beta != 1 + self.impressions - self.clicks):
            raise ValueError("Expected clicks <= impressions, alpha = 1 + clicks, beta = 1 + impressions - clicks")
        return self


class Alternative(AlternativeBase):
    """Stored option, including its database row ID and parent UUID."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    carousel_id: UUID


class InteractionBase(BaseModel):
    """A completed round: a displayed set and at most one click.

    Example:
        {"round": 1, "displayed": [1, 2], "clicked": 1, "reward": 1}
        increases option 1's alpha and option 2's beta by one.
        Use clicked=null and reward=0 when neither option was clicked.
    """

    round: PositiveInt
    displayed: list[PositiveInt] = Field(min_length=1, max_length=20)
    clicked: Optional[PositiveInt] = None
    reward: Annotated[int, Field(ge=0, le=1, strict=True)]

    @model_validator(mode="after")
    def valid_feedback(self):
        """Reject duplicate displays, invisible clicks and conflicting rewards."""
        if len(set(self.displayed)) != len(self.displayed):
            raise ValueError("Displayed alternative IDs must be unique")
        if self.clicked is not None and self.clicked not in self.displayed:
            raise ValueError("Clicked alternative must be displayed")
        if self.reward != int(self.clicked is not None):
            raise ValueError("Reward must be 1 for a click and 0 for no click")
        return self


class Interaction(InteractionBase):
    """Persisted feedback with a generated ID and UTC timestamp."""

    model_config = ConfigDict(from_attributes=True)
    id: int
    carousel_id: UUID
    timestamp: datetime


class CarouselBase(BaseModel):
    """Settings: up to 100 alternatives and up to 20 visible slots."""

    name: Title
    total_alternatives: Annotated[int, Field(ge=2, le=100, strict=True)]
    visible_count: Annotated[int, Field(ge=1, le=20, strict=True)]

    @model_validator(mode="after")
    def visible_fits_total(self):
        """A display cannot contain more alternatives than the carousel has."""
        if self.visible_count > self.total_alternatives:
            raise ValueError("Visible count cannot exceed total alternatives")
        return self


class CarouselCreate(CarouselBase):
    """POST /carousels input; IDs and initial statistics are generated."""

    model_config = ConfigDict(json_schema_extra={"examples": [
        {"name": "Three offers", "total_alternatives": 3, "visible_count": 2}
    ]})


class Carousel(CarouselBase):
    """Complete project; round_number identifies the next feedback round."""

    model_config = ConfigDict(from_attributes=True)
    id: UUID
    created_at: datetime
    round_number: int
    alternatives: list[Alternative] = Field(default_factory=list)
    interactions: list[Interaction] = Field(default_factory=list)


class CarouselUpdate(BaseModel):
    """Manual maintenance payload for the existing partial PUT endpoint.

    Prefer POST /interactions for feedback: it updates counters and history
    together. This endpoint supports teaching exercises and does not reconstruct
    history when counts or the next round are changed manually.
    """

    round_number: Optional[PositiveInt] = None
    alternatives: Optional[list[AlternativeBase]] = None

    @model_validator(mode="after")
    def unique_alternatives(self):
        """Reject multiple updates to one alternative in a single body."""
        ids = [alt.alt_id for alt in self.alternatives or []]
        if len(ids) != len(set(ids)):
            raise ValueError("Alternative IDs must be unique")
        return self


class InteractionCreate(InteractionBase):
    """POST /interactions input; carousel_id is the owning project's UUID."""

    carousel_id: UUID
