from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class BgpNeighborRule(Rule):
    rule_id = "RULE-008"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            if (
                item.category.lower() == "routing"
                and item.observation.lower() == "bgp neighbor state"
                and item.value
            ):
                state = item.value.strip().lower()

                if state not in {"established", "established/"}:
                    return RuleFinding(
                        rule_id=self.rule_id,
                        matched=True,
                        severity="critical",
                        finding="BGP neighbor is not in the ESTABLISHED state.",
                        evidence=[f"BGP neighbor state: {item.value}"],
                        recommended_action=(
                            "Check peer reachability, AS configuration, "
                            "authentication, timers, route policies, and TCP/179."
                        ),
                    )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No BGP neighbor-state issue detected.",
        )