from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class StpTopologyRule(Rule):
    rule_id = "RULE-017"
    threshold = 10

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "stp topology changes" in text and item.value:
                try:
                    changes = float(
                        item.value.strip().split()[0]
                    )
                except ValueError:
                    continue

                if changes >= self.threshold:
                    return RuleFinding(
                        rule_id=self.rule_id,
                        matched=True,
                        severity="medium",
                        finding="Frequent STP topology changes detected.",
                        evidence=[
                            f"STP topology changes: {changes:g}"
                        ],
                        recommended_action=(
                            "Identify the source of topology changes and "
                            "inspect access ports, cabling, and STP configuration."
                        ),
                    )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No excessive STP topology changes detected.",
        )