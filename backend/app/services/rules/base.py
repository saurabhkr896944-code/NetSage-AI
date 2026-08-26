from abc import ABC, abstractmethod

from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding


class Rule(ABC):
    rule_id: str

    @abstractmethod
    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        """Evaluate the rule against the supplied evidence."""
        raise NotImplementedError