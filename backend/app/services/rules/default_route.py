from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class DefaultRouteRule(Rule):
    rule_id = "RULE-028"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "default route" in text and any(
                value in text
                for value in ("missing", "absent", "not found")
            ):
                return RuleFinding(
                    rule_id=self.rule_id,
                    matched=True,
                    severity="high",
                    finding="The required default route is missing.",
                    evidence=[f"Default route: {item.value or ''}"],
                    recommended_action=(
                        "Verify the routing table and restore the appropriate "
                        "default route or dynamic routing advertisement."
                    ),
                )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No missing default route detected.",
        )