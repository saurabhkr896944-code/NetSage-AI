from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class SnmpMonitoringRule(Rule):
    rule_id = "RULE-031"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "snmp polling" in text and any(
                value in text
                for value in ("failed", "failure", "unreachable")
            ):
                return RuleFinding(
                    rule_id=self.rule_id,
                    matched=True,
                    severity="medium",
                    finding="SNMP polling is failing.",
                    evidence=[
                        f"SNMP polling: {item.value or ''}"
                    ],
                    recommended_action=(
                        "Check SNMP community or credentials, source ACLs, "
                        "SNMP configuration, and management connectivity."
                    ),
                )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No SNMP polling failure detected.",
        )