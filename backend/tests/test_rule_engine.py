from app.schemas.evidence import EvidenceItem
from app.services.rule_engine import RuleEngine


def test_rule_engine_detects_high_interface_utilization() -> None:
    evidence = [
        EvidenceItem(
            source="SNMP",
            category="Interface",
            observation="Interface utilization",
            value="96%",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    assert len(findings) == 1
    assert findings[0].rule_id == "RULE-001"
    assert findings[0].matched is True
    assert findings[0].severity == "high"


def test_rule_engine_handles_normal_interface_utilization() -> None:
    evidence = [
        EvidenceItem(
            source="SNMP",
            category="Interface",
            observation="Interface utilization",
            value="45%",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    assert len(findings) == 1
    assert findings[0].matched is False