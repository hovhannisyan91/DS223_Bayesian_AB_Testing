"""Seed input validation; keep these definitions in sync with backend/db/schemas.py."""

from typing import Annotated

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
