from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class MissingVlanRule(Rule):
    rule_id = "RULE-014"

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

            observation = item.observation.lower()
            value = (item.value or "").strip().lower()

            vlan_mismatch = (
                "vlan assignment mismatch" in observation
                and value in {"true", "yes", "detected"}
            )

            vlan_missing = (
                "vlan" in text
                and any(
                    indicator in text
                    for indicator in (
                        "missing",
                        "not configured",
                        "not present",
                        "absent",
                    )
                )
            )

            if vlan_mismatch or vlan_missing:
                return RuleFinding(
                    rule_id=self.rule_id,
                    matched=True,
                    severity="high",
                    finding="VLAN assignment or configuration issue detected.",
                    evidence=[
                        f"{item.observation}: {item.value or ''}"
                    ],
                    recommended_action=(
                        "Verify switchport VLAN configuration and ensure "
                        "connected devices are assigned to the correct VLAN."
                    ),
                )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No VLAN assignment or configuration issue detected.",
        )