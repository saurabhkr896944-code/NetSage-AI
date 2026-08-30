import json
from unittest.mock import Mock

from app.schemas.case import TroubleshootingCase
from app.schemas.diagnosis import Diagnosis
from app.schemas.evidence import EvidenceItem
from app.services.ai.diagnosis_orchestrator import diagnose_case


def test_diagnose_case_runs_complete_pipeline() -> None:
    provider = Mock()

    provider.generate.return_value = json.dumps(
        {
            "case_id": "CASE-001",
            "root_cause": "Interface congestion",
            "supporting_evidence": [
                "Interface utilization: 96%"
            ],
            "confidence": 0.9,
            "recommended_actions": [
                "Investigate traffic source."
            ],
            "uncertainty": [
                "Traffic source has not yet been identified."
            ],
            "requires_human_review": True,
        }
    )

    case = TroubleshootingCase(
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
        expected_action=(
            "Investigate traffic source and evaluate interface capacity"
        ),
    )

    evidence = [
        EvidenceItem(
            source="SNMP",
            category="Interface",
            observation="Interface utilization",
            value="96%",
        )
    ]

    diagnosis = diagnose_case(
        provider,
        case,
        evidence,
    )

    assert isinstance(diagnosis, Diagnosis)

    assert diagnosis.case_id == "CASE-001"
    assert diagnosis.root_cause == "Interface congestion"
    assert diagnosis.confidence == 0.9
    assert diagnosis.requires_human_review is True

    provider.generate.assert_called_once()


def test_diagnose_case_passes_rule_findings_to_llm() -> None:
    provider = Mock()

    provider.generate.return_value = json.dumps(
        {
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
    )

    case = TroubleshootingCase(
        case_id="CASE-001",
        title="High interface utilization",
        device_type="router",
        symptoms=["Packet loss"],
        evidence={
            "Interface utilization": "96%",
        },
        rule_ids=["RULE-001"],
        expected_root_cause="Interface congestion",
        expected_action="Investigate traffic source",
    )

    evidence = [
        EvidenceItem(
            source="SNMP",
            category="Interface",
            observation="Interface utilization",
            value="96%",
        )
    ]

    diagnose_case(
        provider,
        case,
        evidence,
    )

    prompt = provider.generate.call_args.args[0]

    assert "CASE-001" in prompt
    assert "RULE-001" in prompt
    assert "96%" in prompt
    assert "Interface utilization" in prompt


def test_diagnose_case_passes_case_context_to_llm() -> None:
    provider = Mock()

    provider.generate.return_value = json.dumps(
        {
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
    )

    case = TroubleshootingCase(
        case_id="CASE-001",
        title="High interface utilization",
        device_type="router",
        symptoms=["Packet loss"],
        evidence={
            "Interface utilization": "96%",
        },
        rule_ids=["RULE-001"],
        expected_root_cause="Interface congestion",
        expected_action="Investigate traffic source",
    )

    evidence = [
        EvidenceItem(
            source="SNMP",
            category="Interface",
            observation="Interface utilization",
            value="96%",
        )
    ]

    diagnose_case(
        provider,
        case,
        evidence,
    )

    prompt = provider.generate.call_args.args[0]

    assert "High interface utilization" in prompt
    assert "router" in prompt
    assert "Packet loss" in prompt