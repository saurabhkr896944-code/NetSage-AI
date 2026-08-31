from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class StpBlockingRule(Rule):
    rule_id = "RULE-018"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "stp port state" in text and "blocking" in text:
                return RuleFinding(
                    rule_id=self.rule_id,
                    matched=True,
                    severity="medium",
                    finding="STP has placed the affected port in a blocking state.",
                    evidence=[f"STP port state: {item.value or ''}"],
                    recommended_action=(
                        "Verify STP root bridge selection, path cost, "
                        "port priority, and intended redundancy."
                    ),
                )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No unexpected STP blocking condition detected.",
        )