from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule
from app.services.rules.interface_utilization import InterfaceUtilizationRule


class RuleEngine:
    def __init__(self, rules: list[Rule] | None = None) -> None:
        self.rules = rules or [
            InterfaceUtilizationRule(),
        ]

    def evaluate(self, evidence: list[EvidenceItem]) -> list[RuleFinding]:
        return [rule.evaluate(evidence) for rule in self.rules]