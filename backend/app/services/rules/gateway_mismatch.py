from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class GatewayMismatchRule(Rule):
    rule_id = "RULE-013"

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

            if "gateway" not in text:
                continue

            observation = item.observation.lower()
            value = (item.value or "").strip().lower()

            gateway_mismatch = (
                any(
                    indicator in text
                    for indicator in (
                        "mismatch",
                        "incorrect",
                        "wrong",
                    )
                )
            )

            gateway_unreachable = (
                "gateway reachability" in observation
                and value in {
                    "failed",
                    "failure",
                    "unreachable",
                    "false",
                    "no",
                }
            )

            if gateway_mismatch or gateway_unreachable:
                return RuleFinding(
                    rule_id=self.rule_id,
                    matched=True,
                    severity="high",
                    finding=(
                        "Default gateway configuration or "
                        "reachability issue detected."
                    ),
                    evidence=[
                        f"{item.observation}: {item.value or ''}"
                    ],
                    recommended_action=(
                        "Check host gateway configuration, VLAN membership, "
                        "gateway interface status, and Layer 2 connectivity."
                    ),
                )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No default gateway issue detected.",
        )