from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class RoutingLoopRule(Rule):
    rule_id = "RULE-020"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "ttl exceeded" in text and any(
                value in text
                for value in ("true", "yes", "detected")
            ):
                return RuleFinding(
                    rule_id=self.rule_id,
                    matched=True,
                    severity="critical",
                    finding="Evidence indicates a possible routing loop.",
                    evidence=[f"TTL exceeded: {item.value or ''}"],
                    recommended_action=(
                        "Inspect routing tables, route advertisements, "
                        "and next-hop configuration for affected prefixes."
                    ),
                )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No routing-loop condition detected.",
        )