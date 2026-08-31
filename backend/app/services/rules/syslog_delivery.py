from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class SyslogDeliveryRule(Rule):
    rule_id = "RULE-030"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "syslog delivery" in text and any(
                value in text
                for value in ("failed", "failure", "unreachable")
            ):
                return RuleFinding(
                    rule_id=self.rule_id,
                    matched=True,
                    severity="medium",
                    finding="Syslog delivery is failing.",
                    evidence=[
                        f"Syslog delivery: {item.value or ''}"
                    ],
                    recommended_action=(
                        "Verify the syslog server address, transport "
                        "configuration, routing, ACLs, and server availability."
                    ),
                )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No syslog delivery failure detected.",
        )