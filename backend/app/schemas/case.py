from pydantic import BaseModel, Field


class TroubleshootingCase(BaseModel):
    case_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    symptoms: list[str] = Field(min_length=1)
    device_type: str = Field(min_length=1)
    evidence: dict[str, str] = Field(default_factory=dict)
    expected_root_cause: str | None = None
    expected_action: str | None = None