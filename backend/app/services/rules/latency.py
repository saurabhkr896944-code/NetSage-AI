from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class HighLatencyRule(Rule):
    rule_id = "RULE-003"

    threshold = 100.0

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            if (
                item.category.lower() == "connectivity"
                and item.observation.lower() == "latency"
                and item.value
            ):
                raw_value = (
                    item.value.strip()
                    .lower()
                    .replace("ms", "")
                    .strip()
                )

                try:
                    latency = float(raw_value)
                except ValueError:
                    continue

                if latency >= self.threshold:
                    return RuleFinding(
                        rule_id=self.rule_id,
                        matched=True,
                        severity="medium",
                        finding="Network latency exceeds the acceptable threshold.",
                        evidence=[f"Latency: {latency} ms"],
                        recommended_action=(
                            "Check the network path, congestion, routing, "
                            "and upstream connectivity."
                        ),
                    )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No high-latency condition detected.",
        )