from datetime import datetime

from pydantic import BaseModel, Field, field_validator


class EvidenceItem(BaseModel):
    source: str = Field(min_length=1)
    category: str = Field(min_length=1)
    observation: str = Field(min_length=1)
    value: str | None = None
    timestamp: datetime | None = None
    confidence: float = Field(
        default=1.0,
        ge=0.0,
        le=1.0,
    )

    @field_validator(
        "source",
        "category",
        "observation",
    )
    @classmethod
    def validate_text_fields(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError(
                "Evidence text fields cannot be blank."
            )

        return value