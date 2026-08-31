from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class DnsResolutionRule(Rule):
    rule_id = "RULE-006"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            if (
                item.category.lower() == "dns"
                and item.observation.lower() == "dns resolution status"
                and item.value
            ):
                status = item.value.strip().lower()

                if status in {"failed", "failure", "unreachable"}:
                    return RuleFinding(
                        rule_id=self.rule_id,
                        matched=True,
                        severity="high",
                        finding="DNS resolution is failing.",
                        evidence=[
                            f"DNS resolution status: {item.value}"
                        ],
                        recommended_action=(
                            "Check DNS server reachability, DNS configuration, "
                            "records, and network connectivity."
                        ),
                    )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No DNS resolution failure detected.",
        )