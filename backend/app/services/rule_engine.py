from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rule_catalog import get_rule_catalog
from app.services.rules.base import Rule


class RuleEngine:
    def __init__(self, rules: list[Rule] | None = None) -> None:
        self.rules = rules or [
            definition.rule_class()
            for definition in get_rule_catalog()
        ]

    def evaluate(self, evidence: list[EvidenceItem]) -> list[RuleFinding]:
        return [rule.evaluate(evidence) for rule in self.rules]