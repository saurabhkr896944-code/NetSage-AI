from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class PacketLossRule(Rule):
    rule_id = "RULE-002"

    threshold = 5.0

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            if (
                item.category.lower() == "connectivity"
                and item.observation.lower() == "packet loss"
                and item.value
            ):
                raw_value = item.value.strip().replace("%", "")

                try:
                    packet_loss = float(raw_value)
                except ValueError:
                    continue

                if packet_loss >= self.threshold:
                    return RuleFinding(
                        rule_id=self.rule_id,
                        matched=True,
                        severity="high",
                        finding="Packet loss exceeds the acceptable threshold.",
                        evidence=[f"Packet loss: {packet_loss}%"],
                        recommended_action=(
                            "Check the affected link, interface errors, "
                            "congestion, and physical connectivity."
                        ),
                    )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No significant packet loss detected.",
        )