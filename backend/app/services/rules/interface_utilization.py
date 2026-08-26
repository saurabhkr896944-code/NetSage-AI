from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class InterfaceUtilizationRule(Rule):
    rule_id = "RULE-001"

    threshold = 90.0

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            if (
                item.category.lower() == "interface"
                and item.observation.lower() == "interface utilization"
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
                        finding=(
                            "Interface utilization exceeds the "
                            "high-utilization threshold."
                        ),
                        evidence=[
                            f"Interface utilization: {utilization}%"
                        ],
                        recommended_action=(
                            "Investigate the traffic source and "
                            "evaluate interface capacity."
                        ),
                    )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No high interface utilization condition detected.",
        )