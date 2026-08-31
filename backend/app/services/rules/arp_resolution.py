from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class ArpResolutionRule(Rule):
    rule_id = "RULE-019"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "arp resolution" in text and any(
                value in text
                for value in ("failed", "failure", "unresolved")
            ):
                return RuleFinding(
                    rule_id=self.rule_id,
                    matched=True,
                    severity="high",
                    finding="ARP resolution is failing.",
                    evidence=[f"ARP resolution: {item.value or ''}"],
                    recommended_action=(
                        "Check Layer 2 connectivity, ARP tables, VLAN "
                        "configuration, and duplicate addressing."
                    ),
                )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No ARP resolution failure detected.",
        )