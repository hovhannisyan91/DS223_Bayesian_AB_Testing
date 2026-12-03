"""Compatibility exports of the canonical UUID-based product models.

The older integer-ID, four-table design is now a tutorial exercise only.
ETL and the API must use these same tables in the product database.
"""

from app.backend.db.models import Alternative, Carousel, Interaction

__all__ = ["Alternative", "Carousel", "Interaction"]
