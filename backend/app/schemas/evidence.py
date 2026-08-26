from datetime import datetime

from pydantic import BaseModel, Field


class EvidenceItem(BaseModel):
    source: str = Field(min_length=1)
    category: str = Field(min_length=1)
    observation: str = Field(min_length=1)
    value: str | None = None
    timestamp: datetime | None = None
    confidence: float = Field(default=1.0, ge=0.0, le=1.0)