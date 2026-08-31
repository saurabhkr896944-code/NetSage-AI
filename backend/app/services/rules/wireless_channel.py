from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class WirelessChannelRule(Rule):
    rule_id = "RULE-033"
    threshold = 85.0

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "channel utilization" in text and item.value:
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
                            "Wireless channel utilization indicates "
                            "significant RF contention."
                        ),
                        evidence=[
                            f"Channel utilization: {utilization}%"
                        ],
                        recommended_action=(
                            "Inspect RF interference, channel utilization, "
                            "channel assignment, and nearby wireless networks."
                        ),
                    )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No excessive wireless channel utilization detected.",
        )