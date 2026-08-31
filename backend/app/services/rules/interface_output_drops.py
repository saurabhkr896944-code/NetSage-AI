from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class InterfaceOutputDropsRule(Rule):
    rule_id = "RULE-026"
    threshold = 1

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "output drops" in text and item.value:
                try:
                    drops = int(item.value.strip().split()[0])
                except ValueError:
                    continue

                if drops >= self.threshold:
                    return RuleFinding(
                        rule_id=self.rule_id,
                        matched=True,
                        severity="high",
                        finding="Interface output drops are present.",
                        evidence=[f"Output drops: {drops}"],
                        recommended_action=(
                            "Check interface utilization, queue statistics, "
                            "traffic patterns, and link capacity."
                        ),
                    )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No interface output drops detected.",
        )