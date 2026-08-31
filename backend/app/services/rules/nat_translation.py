from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class NatTranslationRule(Rule):
    rule_id = "RULE-023"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "nat translations" in text and item.value:
                try:
                    translations = int(
                        item.value.strip().split()[0]
                    )
                except ValueError:
                    continue

                if translations == 0:
                    return RuleFinding(
                        rule_id=self.rule_id,
                        matched=True,
                        severity="high",
                        finding="No NAT translations are being created.",
                        evidence=[
                            f"NAT translations: {translations}"
                        ],
                        recommended_action=(
                            "Check NAT rules, inside and outside interfaces, "
                            "address pools, and translation counters."
                        ),
                    )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No NAT translation failure detected.",
        )