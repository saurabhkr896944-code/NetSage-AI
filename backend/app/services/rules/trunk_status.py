from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class TrunkStatusRule(Rule):
    rule_id = "RULE-016"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "trunk" in text and any(
                value in text
                for value in ("down", "failed", "inactive")
            ):
                return RuleFinding(
                    rule_id=self.rule_id,
                    matched=True,
                    severity="high",
                    finding="802.1Q trunk link is down or inactive.",
                    evidence=[f"{item.observation}: {item.value or ''}"],
                    recommended_action=(
                        "Check trunk configuration, physical connectivity, "
                        "allowed VLANs, and encapsulation settings."
                    ),
                )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No trunk-link failure detected.",
        )