import json
from unittest.mock import Mock

import pytest

from app.schemas.case import TroubleshootingCase
from app.schemas.diagnosis import Diagnosis
from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding

from app.services.ai.diagnosis import create_llm_diagnosis
from app.services.ai.response_parser import DiagnosisParseError


def _build_case() -> TroubleshootingCase:
    return TroubleshootingCase(
        case_id="CASE-001",
        title="High interface utilization",
        device_type="router",
        symptoms=[
            "Packet loss",
            "Slow application response",
        ],
        evidence={
            "Interface utilization": "96%",
        },
        rule_ids=["RULE-001"],
        expected_root_cause="Interface congestion",
        expected_action="Investigate traffic source",
    )


def _build_evidence() -> list[EvidenceItem]:
    return [
        EvidenceItem(
            source="SNMP",
            category="Interface",
            observation="Interface utilization",
            value="96%",
        )
    ]


def _build_findings() -> list[RuleFinding]:
    return [
        RuleFinding(
            rule_id="RULE-001",
            matched=True,
            severity="high",
            finding="Interface utilization exceeds threshold.",
            evidence=[
                "Interface utilization: 96%"
            ],
            recommended_action="Investigate traffic source.",
        )
    ]


def test_grounded_llm_diagnosis_is_accepted() -> None:
    provider = Mock()

    provider.generate.return_value = json.dumps(
        {
            "case_id": "CASE-001",
            "root_cause": "Interface congestion",
            "supporting_evidence": [
                "Interface utilization: 96%"
            ],
            "confidence": 0.85,
            "recommended_actions": [
                "Investigate traffic source."
            ],
            "uncertainty": [
                "Further validation is recommended."
            ],
            "requires_human_review": True,
        }
    )

    result = create_llm_diagnosis(
        provider,
        _build_case(),
        _build_evidence(),
        _build_findings(),
    )

    assert isinstance(result, Diagnosis)
    assert result.case_id == "CASE-001"


def test_ungrounded_llm_diagnosis_is_rejected() -> None:
    provider = Mock()

    provider.generate.return_value = json.dumps(
        {
            "case_id": "CASE-001",
            "root_cause": "Unknown hardware failure",
            "supporting_evidence": [
                "Hardware temperature reached 95 degrees."
            ],
            "confidence": 0.95,
            "recommended_actions": [
                "Replace the hardware."
            ],
            "uncertainty": [],
            "requires_human_review": False,
        }
    )

    with pytest.raises(DiagnosisParseError):
        create_llm_diagnosis(
            provider,
            _build_case(),
            _build_evidence(),
            _build_findings(),
        )


def test_llm_diagnosis_requires_supporting_evidence() -> None:
    provider = Mock()

    provider.generate.return_value = json.dumps(
        {
            "case_id": "CASE-001",
            "root_cause": "Interface congestion",
            "supporting_evidence": [],
            "confidence": 0.8,
            "recommended_actions": [
                "Investigate traffic source."
            ],
            "uncertainty": [],
            "requires_human_review": True,
        }
    )

    with pytest.raises(DiagnosisParseError):
        create_llm_diagnosis(
            provider,
            _build_case(),
            _build_evidence(),
            _build_findings(),
        )