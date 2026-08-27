from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class InterfaceStatusRule(Rule):
    rule_id = "RULE-004"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            if (
                item.category.lower() == "interface"
                and item.observation.lower() == "interface status"
                and item.value
            ):
                status = item.value.strip().lower()

                if status in {"down", "administratively down"}:
                    return RuleFinding(
                        rule_id=self.rule_id,
                        matched=True,
                        severity="critical",
                        finding="The network interface is down.",
                        evidence=[f"Interface status: {item.value}"],
                        recommended_action=(
                            "Check the interface configuration, physical link, "
                            "cabling, and connected device."
                        ),
                    )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No interface-down condition detected.",
        )