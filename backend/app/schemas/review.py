from datetime import datetime

from pydantic import BaseModel, Field


class ReviewRequest(BaseModel):
    approved: bool
    notes: str | None = Field(
        default=None,
        max_length=2000,
    )


class ReviewResponse(BaseModel):
    diagnosis_id: int
    approved: bool
    notes: str | None = None
    reviewed_at: datetime