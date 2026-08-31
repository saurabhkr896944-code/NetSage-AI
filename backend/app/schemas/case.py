from pydantic import BaseModel, Field


class TroubleshootingCase(BaseModel):
    case_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    device_type: str = Field(min_length=1)

    symptoms: list[str] = Field(min_length=1)

    evidence: dict[str, str] = Field(
        default_factory=dict
    )

    topology_note: str | None = None

    show_output: str | None = None

    rule_ids: list[str] = Field(
        default_factory=list
    )

    expected_root_cause: str | None = None

    expected_action: str | None = None

    osi_layer: str | None = None

    concept: str | None = None

    severity: str | None = None