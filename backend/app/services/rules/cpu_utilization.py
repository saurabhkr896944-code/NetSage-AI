from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class CpuUtilizationRule(Rule):
    rule_id = "RULE-009"

    threshold = 85.0

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            if (
                item.category.lower() == "device"
                and item.observation.lower() == "cpu utilization"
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
                        finding="Device CPU utilization is unusually high.",
                        evidence=[f"CPU utilization: {utilization}%"],
                        recommended_action=(
                            "Identify the processes consuming CPU and check "
                            "for traffic spikes, control-plane activity, or faults."
                        ),
                    )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No high CPU utilization detected.",
        )