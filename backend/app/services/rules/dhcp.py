from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class DhcpRule(Rule):
    rule_id = "RULE-007"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            if (
                item.category.lower() == "dhcp"
                and item.observation.lower() == "dhcp lease status"
                and item.value
            ):
                status = item.value.strip().lower()

                if status in {"failed", "failure", "expired"}:
                    return RuleFinding(
                        rule_id=self.rule_id,
                        matched=True,
                        severity="high",
                        finding="DHCP lease acquisition is failing.",
                        evidence=[
                            f"DHCP lease status: {item.value}"
                        ],
                        recommended_action=(
                            "Check DHCP server availability, VLAN configuration, "
                            "DHCP relay settings, and address-pool capacity."
                        ),
                    )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No DHCP lease failure detected.",
        )