import pytest

from app.services.evidence_ingestion import (
    EvidenceIngestionError,
    ingest_evidence,
)


def test_ingest_valid_evidence() -> None:
    raw_evidence = [
        {
            "source": "SNMP",
            "category": "Interface",
            "observation": "Interface utilization",
            "value": "96%",
        }
    ]

    evidence = ingest_evidence(raw_evidence)

    assert len(evidence) == 1
    assert evidence[0].source == "SNMP"
    assert evidence[0].category == "Interface"
    assert evidence[0].observation == "Interface utilization"
    assert evidence[0].value == "96%"


def test_ingest_multiple_evidence_items() -> None:
    raw_evidence = [
        {
            "source": "SNMP",
            "category": "Interface",
            "observation": "Interface utilization",
            "value": "96%",
        },
        {
            "source": "Ping",
            "category": "Connectivity",
            "observation": "Packet loss",
            "value": "20%",
        },
    ]

    evidence = ingest_evidence(raw_evidence)

    assert len(evidence) == 2
    assert evidence[0].source == "SNMP"
    assert evidence[1].source == "Ping"


def test_ingest_rejects_invalid_evidence() -> None:
    raw_evidence = [
        {
            "source": "SNMP",
            "category": "Interface",
        }
    ]

    with pytest.raises(
        EvidenceIngestionError,
        match="Invalid evidence item",
    ):
        ingest_evidence(raw_evidence)


def test_ingest_rejects_non_object_item() -> None:
    raw_evidence = [
        "invalid evidence",
    ]

    with pytest.raises(
        EvidenceIngestionError,
        match="must be an object",
    ):
        ingest_evidence(raw_evidence)


def test_ingest_rejects_empty_evidence() -> None:
    with pytest.raises(
        EvidenceIngestionError,
        match="At least one evidence item is required",
    ):
        ingest_evidence([])