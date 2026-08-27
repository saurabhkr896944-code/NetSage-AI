from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class MemoryUtilizationRule(Rule):
    rule_id = "RULE-010"

    threshold = 85.0

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            if (
                item.category.lower() == "device"
                and item.observation.lower() == "memory utilization"
                and item.value
            ):
                raw_value = item.value.strip().replace("%", "")

                try:
                    utilization = float(raw_value)
                except ValueError:
                    continue

                if utilization >= self.threshold:
                    return RuleFinding(
                        rule_id=self.rule_id,
                        matched=True,
                        severity="high",
                        finding="Device memory utilization is unusually high.",
                        evidence=[f"Memory utilization: {utilization}%"],
                        recommended_action=(
                            "Identify memory-intensive processes and investigate "
                            "memory leaks, large tables, or abnormal device activity."
                        ),
                    )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No high memory utilization detected.",
        )