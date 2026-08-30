from pydantic import BaseModel, Field

from app.schemas.evidence import EvidenceItem


class DiagnosisRequest(BaseModel):
    case_id: str = Field(min_length=1)
    evidence: list[EvidenceItem] = Field(min_length=1)