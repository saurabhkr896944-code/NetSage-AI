import json

import pytest

from app.services.ai.response_parser import (
    DiagnosisParseError,
    parse_diagnosis_response,
)


def valid_diagnosis_payload() -> dict:
    return {
        "case_id": "CASE-001",
        "root_cause": "Interface congestion",
        "supporting_evidence": [
            "Interface utilization: 96%"
        ],
        "confidence": 0.8,
        "recommended_actions": [
            "Investigate traffic source."
        ],
        "uncertainty": [
            "Further validation is recommended."
        ],
        "requires_human_review": True,
    }


def test_parse_valid_diagnosis() -> None:
    response = json.dumps(valid_diagnosis_payload())

    diagnosis = parse_diagnosis_response(response)

    assert diagnosis.case_id == "CASE-001"
    assert diagnosis.root_cause == "Interface congestion"
    assert diagnosis.confidence == 0.8
    assert diagnosis.requires_human_review is True


def test_parse_invalid_json() -> None:
    with pytest.raises(
        DiagnosisParseError,
        match="not valid JSON",
    ):
        parse_diagnosis_response(
            "This is not JSON."
        )


def test_parse_schema_invalid_response() -> None:
    payload = valid_diagnosis_payload()

    payload["confidence"] = "not-a-number"

    with pytest.raises(
        DiagnosisParseError,
        match="does not match the Diagnosis schema",
    ):
        parse_diagnosis_response(
            json.dumps(payload)
        )


def test_parse_empty_response() -> None:
    with pytest.raises(
        DiagnosisParseError,
        match="empty response",
    ):
        parse_diagnosis_response("")