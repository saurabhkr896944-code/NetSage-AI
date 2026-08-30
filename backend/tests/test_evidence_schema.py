import pytest
from pydantic import ValidationError

from app.schemas.evidence import EvidenceItem


def test_evidence_item_schema() -> None:
    evidence = EvidenceItem(
        source="SNMP",
        category="Interface",
        observation="Interface utilization",
        value="96%",
        confidence=1.0,
    )

    assert evidence.source == "SNMP"
    assert evidence.category == "Interface"
    assert evidence.value == "96%"
    assert evidence.confidence == 1.0


def test_evidence_item_strips_text_fields() -> None:
    evidence = EvidenceItem(
        source=" SNMP ",
        category=" Interface ",
        observation=" Interface utilization ",
        value="96%",
    )

    assert evidence.source == "SNMP"
    assert evidence.category == "Interface"
    assert evidence.observation == "Interface utilization"


def test_evidence_item_rejects_blank_source() -> None:
    with pytest.raises(ValidationError):
        EvidenceItem(
            source="   ",
            category="Interface",
            observation="Interface utilization",
        )


def test_evidence_item_rejects_blank_category() -> None:
    with pytest.raises(ValidationError):
        EvidenceItem(
            source="SNMP",
            category="   ",
            observation="Interface utilization",
        )


def test_evidence_item_rejects_blank_observation() -> None:
    with pytest.raises(ValidationError):
        EvidenceItem(
            source="SNMP",
            category="Interface",
            observation="   ",
        )


def test_evidence_item_rejects_invalid_confidence() -> None:
    with pytest.raises(ValidationError):
        EvidenceItem(
            source="SNMP",
            category="Interface",
            observation="Interface utilization",
            confidence=1.5,
        )