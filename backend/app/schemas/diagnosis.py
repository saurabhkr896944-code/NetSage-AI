from pydantic import BaseModel, Field


class Diagnosis(BaseModel):
    diagnosis_id: int | None = None

    case_id: str = Field(
        min_length=1,
    )

    root_cause: str = Field(
        min_length=1,
    )

    supporting_evidence: list[str] = Field(
        min_length=1,
    )

    confidence: float = Field(
        ge=0.0,
        le=1.0,
    )

    recommended_actions: list[str] = Field(
        min_length=1,
    )

    uncertainty: list[str] = Field(
        default_factory=list,
    )

    requires_human_review: bool = True