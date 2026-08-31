from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class NextHopRule(Rule):
    rule_id = "RULE-021"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "next-hop reachability" in text and any(
                value in text
                for value in ("failed", "unreachable", "invalid")
            ):
                return RuleFinding(
                    rule_id=self.rule_id,
                    matched=True,
                    severity="high",
                    finding="Configured next hop is unreachable or invalid.",
                    evidence=[
                        f"Next-hop reachability: {item.value or ''}"
                    ],
                    recommended_action=(
                        "Verify the next-hop address, routing table entries, "
                        "and connectivity to the next-hop device."
                    ),
                )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No next-hop reachability issue detected.",
        )