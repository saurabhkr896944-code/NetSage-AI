from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class AclBlockingRule(Rule):
    rule_id = "RULE-022"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "acl deny matches" in text and any(
                value in text
                for value in ("true", "yes", "detected")
            ):
                return RuleFinding(
                    rule_id=self.rule_id,
                    matched=True,
                    severity="high",
                    finding="An ACL rule is blocking the affected traffic.",
                    evidence=[f"ACL deny matches: {item.value or ''}"],
                    recommended_action=(
                        "Review ACL entries and verify the required source, "
                        "destination, protocol, and port traffic is permitted."
                    ),
                )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No ACL traffic-blocking condition detected.",
        )