from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class WrongMaskRule(Rule):
    rule_id = "RULE-012"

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
                "mask" in text
                and any(
                    value in text
                    for value in (
                        "mismatch",
                        "incorrect",
                        "wrong",
                        "invalid",
                    )
                )
            ):
                return RuleFinding(
                    rule_id=self.rule_id,
                    matched=True,
                    severity="high",
                    finding="Incorrect subnet mask detected",
                    evidence=[item.observation],
                    recommended_action=(
                        "Verify the host and interface subnet masks "
                        "against the intended network prefix."
                    ),
                )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="high",
            finding="No incorrect subnet mask detected",
        )