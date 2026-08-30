def test_llm_diagnosis_uses_provider() -> None:
    import json
    from unittest.mock import Mock

    from app.schemas.case import TroubleshootingCase
    from app.schemas.diagnosis import Diagnosis
    from app.schemas.evidence import EvidenceItem
    from app.schemas.rule import RuleFinding
    from app.services.ai.diagnosis import create_llm_diagnosis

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

    findings = [
        RuleFinding(
            rule_id="RULE-001",
            matched=True,
            severity="high",
            finding="Interface utilization exceeds threshold.",
            evidence=["Interface utilization: 96%"],
            recommended_action="Investigate traffic source.",
        )
    ]

    result = create_llm_diagnosis(
        provider,
        case,
        evidence,
        findings,
    )

    assert isinstance(result, Diagnosis)
    assert result.case_id == "CASE-001"
    assert result.root_cause == "Interface congestion"
    assert result.confidence == 0.8
    assert result.requires_human_review is True

    provider.generate.assert_called_once()
    
def test_llm_diagnosis_rejects_invalid_response() -> None:
    from unittest.mock import Mock

    import pytest

    from app.schemas.case import TroubleshootingCase
    from app.services.ai.diagnosis import create_llm_diagnosis
    from app.services.ai.response_parser import DiagnosisParseError

    provider = Mock()
    provider.generate.return_value = "invalid response"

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

    with pytest.raises(DiagnosisParseError):
        create_llm_diagnosis(
            provider,
            case,
            [],
            [],
        )