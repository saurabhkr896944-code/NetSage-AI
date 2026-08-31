from pathlib import Path

from app.schemas.case import TroubleshootingCase
from app.schemas.evidence import EvidenceItem
from app.services.case_analyzer import analyze_case
from app.services.case_loader import load_cases


CASE_DATASET = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "cases"
    / "cases.csv"
)


EVIDENCE_CATEGORY_BY_CASE = {
    "CASE-001": "Interface",
    "CASE-002": "Connectivity",
    "CASE-003": "Connectivity",
    "CASE-004": "Interface",
    "CASE-005": "Routing",
    "CASE-006": "DNS",
    "CASE-007": "DHCP",
    "CASE-008": "Routing",
    "CASE-009": "Device",
    "CASE-010": "Device",
    "CASE-011": "VLAN",
    "CASE-012": "Switching",
    "CASE-013": "Switching",
    "CASE-014": "Switching",
    "CASE-015": "Addressing",
    "CASE-016": "Addressing",
    "CASE-017": "Gateway",
    "CASE-018": "Routing",
    "CASE-019": "Routing",
    "CASE-020": "Routing",
    "CASE-021": "Security",
    "CASE-022": "NAT",
    "CASE-023": "Interface",
    "CASE-024": "Interface",
    "CASE-025": "Interface",
    "CASE-026": "Interface",
    "CASE-027": "Routing",
    "CASE-028": "Management",
    "CASE-029": "Management",
    "CASE-030": "Management",
    "CASE-031": "Wireless",
    "CASE-032": "Wireless",
    "CASE-033": "Wireless",
}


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


def test_all_dataset_cases_have_supported_evidence_categories() -> None:
    cases = load_cases(CASE_DATASET)

    assert len(cases) == 33

    case_ids = {
        case.case_id
        for case in cases
    }

    assert case_ids == set(EVIDENCE_CATEGORY_BY_CASE)


def test_all_dataset_cases_run_their_assigned_rule() -> None:
    cases = load_cases(CASE_DATASET)

    assert len(cases) == 33

    for case in cases:
        assert len(case.rule_ids) == 1, (
            f"{case.case_id} must have exactly one rule"
        )

        category = EVIDENCE_CATEGORY_BY_CASE[case.case_id]

        evidence_items = [
            EvidenceItem(
                source="Dataset",
                category=category,
                observation=key,
                value=value,
            )
            for key, value in case.evidence.items()
        ]

        findings = analyze_case(
            case,
            evidence_items,
        )

        assert len(findings) == 1, (
            f"{case.case_id} should produce exactly one finding"
        )

        finding = findings[0]

        assert finding.rule_id == case.rule_ids[0], (
            f"{case.case_id} expected "
            f"{case.rule_ids[0]} but got "
            f"{finding.rule_id}"
        )

        assert finding.matched is True, (
            f"{case.case_id} did not match "
            f"{case.rule_ids[0]}"
        )