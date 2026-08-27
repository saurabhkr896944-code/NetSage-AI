from app.schemas.evidence import EvidenceItem
from app.services.rule_engine import RuleEngine
from app.services.rules.interface_utilization import InterfaceUtilizationRule


def test_rule_engine_accepts_custom_rules() -> None:
    engine = RuleEngine(
        rules=[
            InterfaceUtilizationRule(),
        ]
    )

    evidence = [
        EvidenceItem(
            source="SNMP",
            category="Interface",
            observation="Interface utilization",
            value="95%",
        )
    ]

    findings = engine.evaluate(evidence)

    assert len(findings) == 1
    assert findings[0].rule_id == "RULE-001"
    assert findings[0].matched is True