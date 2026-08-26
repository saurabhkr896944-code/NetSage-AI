from pydantic import BaseModel, Field


class RuleFinding(BaseModel):
    rule_id: str = Field(min_length=1)
    matched: bool
    severity: str = Field(min_length=1)
    finding: str = Field(min_length=1)
    evidence: list[str] = Field(default_factory=list)
    recommended_action: str | None = None