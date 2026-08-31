from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class MtuMismatchRule(Rule):
    rule_id = "RULE-024"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "path mtu mismatch" in text and any(
                value in text
                for value in ("true", "yes", "detected")
            ):
                return RuleFinding(
                    rule_id=self.rule_id,
                    matched=True,
                    severity="medium",
                    finding="A path MTU mismatch has been detected.",
                    evidence=[
                        f"Path MTU mismatch: {item.value or ''}"
                    ],
                    recommended_action=(
                        "Compare MTU settings along the path and verify "
                        "fragmentation or PMTUD behavior."
                    ),
                )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No path MTU mismatch detected.",
        )