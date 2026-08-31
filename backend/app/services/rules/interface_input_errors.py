from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class InterfaceInputErrorsRule(Rule):
    rule_id = "RULE-025"
    threshold = 1

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "input errors" in text and item.value:
                try:
                    errors = int(item.value.strip().split()[0])
                except ValueError:
                    continue

                if errors >= self.threshold:
                    return RuleFinding(
                        rule_id=self.rule_id,
                        matched=True,
                        severity="high",
                        finding="Interface input errors are present.",
                        evidence=[f"Input errors: {errors}"],
                        recommended_action=(
                            "Inspect cabling, transceivers, duplex settings, "
                            "interface counters, and physical-layer conditions."
                        ),
                    )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No interface input errors detected.",
        )