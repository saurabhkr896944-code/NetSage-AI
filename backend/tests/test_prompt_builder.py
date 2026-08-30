from app.schemas.case import TroubleshootingCase
from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.ai.prompt_builder import build_diagnosis_prompt


def test_diagnosis_prompt_contains_case_information() -> None:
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

    prompt = build_diagnosis_prompt(
        case,
        evidence,
        findings,
    )

    assert "CASE-001" in prompt
    assert "High interface utilization" in prompt
    assert "96%" in prompt
    assert "RULE-001" in prompt
    assert "Do not invent evidence" in prompt


def test_diagnosis_prompt_contains_responsible_ai_instructions() -> None:
    case = TroubleshootingCase(
        case_id="CASE-TEST",
        title="Test case",
        device_type="router",
        symptoms=["Connectivity issue"],
        evidence={
            "Observation": "Test",
        },
        rule_ids=[],
        expected_root_cause="Test",
        expected_action="Investigate",
    )

    prompt = build_diagnosis_prompt(
        case,
        [],
        [],
    )

    assert "State uncertainty clearly" in prompt
    assert "require human review" in prompt