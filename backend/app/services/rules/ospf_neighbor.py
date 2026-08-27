from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.rules.base import Rule


class OspfNeighborRule(Rule):
    rule_id = "RULE-005"

    def evaluate(self, evidence: list[EvidenceItem]) -> RuleFinding:
        for item in evidence:
            if (
                item.category.lower() == "routing"
                and item.observation.lower() == "ospf neighbor state"
                and item.value
            ):
                state = item.value.strip().lower()

                if state not in {"full", "full/"}:
                    return RuleFinding(
                        rule_id=self.rule_id,
                        matched=True,
                        severity="high",
                        finding="OSPF neighbor is not in the FULL state.",
                        evidence=[f"OSPF neighbor state: {item.value}"],
                        recommended_action=(
                            "Check OSPF adjacency parameters, interface "
                            "connectivity, area configuration, timers, "
                            "authentication, and MTU."
                        ),
                    )

        return RuleFinding(
            rule_id=self.rule_id,
            matched=False,
            severity="info",
            finding="No OSPF neighbor-state issue detected.",
        )