from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class LinkFlappingRule(Rule):
    rule_id = "RULE-027"
    threshold = 5

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "link transitions" in text and item.value:
                try:
                    transitions = int(
                        item.value.strip().split()[0]
                    )
                except ValueError:
                    continue

                if transitions >= self.threshold:
                    return RuleFinding(
                        rule_id=self.rule_id,
                        matched=True,
                        severity="high",
                        finding="Frequent interface link transitions detected.",
                        evidence=[
                            f"Link transitions: {transitions}"
                        ],
                        recommended_action=(
                            "Inspect physical cabling, optics, interface errors, "
                            "speed, duplex, and connected-device stability."
                        ),
                    )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No significant link flapping detected.",
        )