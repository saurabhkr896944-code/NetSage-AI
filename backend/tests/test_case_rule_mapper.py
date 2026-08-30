from app.schemas.case import TroubleshootingCase
from app.services.case_rule_mapper import get_rules_for_case


def test_case_rule_mapper_returns_assigned_rule() -> None:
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

    rules = get_rules_for_case(case)

    assert len(rules) == 1
    assert rules[0].rule_id == "RULE-001"


def test_case_rule_mapper_returns_multiple_rules() -> None:
    case = TroubleshootingCase(
        case_id="CASE-TEST",
        title="Combined network issue",
        device_type="router",
        symptoms=["Connectivity degradation"],
        evidence={
            "Interface utilization": "95%",
        },
        rule_ids=[
            "RULE-001",
            "RULE-003",
        ],
        expected_root_cause="Multiple network conditions",
        expected_action="Investigate affected network conditions",
    )

    rules = get_rules_for_case(case)

    assert len(rules) == 2
    assert {rule.rule_id for rule in rules} == {
        "RULE-001",
        "RULE-003",
    }


def test_case_without_rule_mapping_returns_empty_list() -> None:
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
        expected_action="Verify switchport VLAN configuration",
    )

    rules = get_rules_for_case(case)

    assert rules == []