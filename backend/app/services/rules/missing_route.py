from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class MissingRouteRule(Rule):
    rule_id = "RULE-015"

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
                "route" in text
                and any(
                    value in text
                    for value in (
                        "missing",
                        "not found",
                        "absent",
                        "unreachable",
                    )
                )
            ):
                return RuleFinding(
                    rule_id=self.rule_id,
                    matched=True,
                    severity="high",
                    finding="Required route is missing or unreachable",
                    evidence=[item.observation],
                    recommended_action=(
                        "Verify the routing table, next hop, "
                        "static route configuration, and dynamic "
                        "routing advertisements."
                    ),
                )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="high",
            finding="No missing route detected",
        )