from app.schemas.case import TroubleshootingCase
from app.schemas.evidence import EvidenceItem
from app.services.case_analyzer import analyze_case


def test_case_analyzer_runs_assigned_rule() -> None:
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

    findings = analyze_case(case, evidence)

    assert len(findings) == 1
    assert findings[0].rule_id == "RULE-001"
    assert findings[0].matched is True
    assert findings[0].severity == "high"


def test_case_analyzer_does_not_run_unassigned_rules() -> None:
    case = TroubleshootingCase(
        case_id="CASE-001",
        title="High interface utilization",
        device_type="router",
        symptoms=["Slow application response"],
        evidence={
            "Interface utilization": "96%",
        },
        rule_ids=["RULE-001"],
        expected_root_cause="Interface congestion",
        expected_action="Investigate interface utilization",
    )

    evidence = [
        EvidenceItem(
            source="Ping",
            category="Connectivity",
            observation="Packet loss",
            value="20%",
        ),
    ]

    findings = analyze_case(case, evidence)

    assert len(findings) == 1
    assert findings[0].rule_id == "RULE-001"
    assert findings[0].matched is False


def test_case_analyzer_handles_case_without_rules() -> None:
    case = TroubleshootingCase(
        case_id="CASE-011",
        title="VLAN mismatch",
        device_type="switch",
        symptoms=["Host cannot communicate"],
        evidence={
            "VLAN assignment mismatch": "true",
        },
        rule_ids=[],
        expected_root_cause="Incorrect VLAN assignment",
        expected_action="Verify VLAN configuration",
    )

    evidence = [
        EvidenceItem(
            source="CLI",
            category="VLAN",
            observation="VLAN assignment mismatch",
            value="true",
        )
    ]

    findings = analyze_case(case, evidence)

    assert findings == []