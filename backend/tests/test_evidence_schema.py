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