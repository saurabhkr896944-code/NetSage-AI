from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class NtpSynchronizationRule(Rule):
    rule_id = "RULE-029"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "ntp synchronization" in text and any(
                value in text
                for value in ("failed", "failure", "unsynchronized")
            ):
                return RuleFinding(
                    rule_id=self.rule_id,
                    matched=True,
                    severity="medium",
                    finding="NTP synchronization is failing.",
                    evidence=[
                        f"NTP synchronization: {item.value or ''}"
                    ],
                    recommended_action=(
                        "Check NTP server reachability, configuration, "
                        "source interface, authentication, and clock settings."
                    ),
                )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No NTP synchronization failure detected.",
        )