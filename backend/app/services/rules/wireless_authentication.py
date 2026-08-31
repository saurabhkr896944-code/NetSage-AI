from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class WirelessAuthenticationRule(Rule):
    rule_id = "RULE-032"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            text = (
                f"{item.category} {item.observation} "
                f"{item.value or ''}"
            ).lower()

            if "802.1x authentication status" in text and any(
                value in text
                for value in ("failed", "failure", "rejected")
            ):
                return RuleFinding(
                    rule_id=self.rule_id,
                    matched=True,
                    severity="high",
                    finding="Wireless client 802.1X authentication is failing.",
                    evidence=[
                        f"802.1X authentication status: "
                        f"{item.value or ''}"
                    ],
                    recommended_action=(
                        "Check client credentials, authentication-server "
                        "reachability, 802.1X configuration, and WLAN policy."
                    ),
                )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No wireless authentication failure detected.",
        )