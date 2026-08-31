from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class DuplicateIpRule(Rule):
    rule_id = "RULE-011"

    def evaluate(
        self,
        evidence: list[EvidenceItem],
    ) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} "
                f"{item.observation} "
                f"{item.value or ''}"
            ).lower()

            if (
                "duplicate ip" in text
                and any(
                    value in text
                    for value in ("true", "yes", "detected", "duplicate")
                )
            ):
                return RuleFinding(
                    rule_id=self.rule_id,
                    matched=True,
                    severity="critical",
                    finding="Duplicate IP address detected",
                    evidence=[item.observation],
                    recommended_action=(
                        "Identify the devices using the duplicate "
                        "IP address and correct the IP configuration."
                    ),
                )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="critical",
            finding="No duplicate IP address detected",
        )