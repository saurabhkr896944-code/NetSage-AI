from app.schemas.case import TroubleshootingCase
from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.case_rule_mapper import get_rules_for_case


def analyze_case(
    case: TroubleshootingCase,
    evidence: list[EvidenceItem],
) -> list[RuleFinding]:
    rules = get_rules_for_case(case)

    return [
        rule.evaluate(evidence)
        for rule in rules
    ]