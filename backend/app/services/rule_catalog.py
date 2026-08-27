from dataclasses import dataclass

from app.services.rules.base import Rule
from app.services.rules.bgp_neighbor import BgpNeighborRule
from app.services.rules.cpu_utilization import CpuUtilizationRule
from app.services.rules.dhcp import DhcpRule
from app.services.rules.dns_resolution import DnsResolutionRule
from app.services.rules.interface_status import InterfaceStatusRule
from app.services.rules.interface_utilization import InterfaceUtilizationRule
from app.services.rules.latency import HighLatencyRule
from app.services.rules.memory_utilization import MemoryUtilizationRule
from app.services.rules.ospf_neighbor import OspfNeighborRule
from app.services.rules.packet_loss import PacketLossRule


@dataclass(frozen=True)
class RuleDefinition:
    rule_id: str
    name: str
    category: str
    severity: str
    rule_class: type[Rule]


RULE_CATALOG: tuple[RuleDefinition, ...] = (
    RuleDefinition(
        rule_id="RULE-001",
        name="High Interface Utilization",
        category="Interface",
        severity="high",
        rule_class=InterfaceUtilizationRule,
    ),
    RuleDefinition(
        rule_id="RULE-002",
        name="Packet Loss",
        category="Connectivity",
        severity="high",
        rule_class=PacketLossRule,
    ),
    RuleDefinition(
        rule_id="RULE-003",
        name="High Latency",
        category="Connectivity",
        severity="medium",
        rule_class=HighLatencyRule,
    ),
    RuleDefinition(
        rule_id="RULE-004",
        name="Interface Down",
        category="Interface",
        severity="critical",
        rule_class=InterfaceStatusRule,
    ),
    RuleDefinition(
        rule_id="RULE-005",
        name="OSPF Neighbor Issue",
        category="Routing",
        severity="high",
        rule_class=OspfNeighborRule,
    ),
    RuleDefinition(
        rule_id="RULE-006",
        name="DNS Resolution Failure",
        category="DNS",
        severity="high",
        rule_class=DnsResolutionRule,
    ),
    RuleDefinition(
        rule_id="RULE-007",
        name="DHCP Failure",
        category="DHCP",
        severity="high",
        rule_class=DhcpRule,
    ),
    RuleDefinition(
        rule_id="RULE-008",
        name="BGP Neighbor Issue",
        category="Routing",
        severity="critical",
        rule_class=BgpNeighborRule,
    ),
    RuleDefinition(
        rule_id="RULE-009",
        name="High CPU Utilization",
        category="Device",
        severity="high",
        rule_class=CpuUtilizationRule,
    ),
    RuleDefinition(
        rule_id="RULE-010",
        name="High Memory Utilization",
        category="Device",
        severity="high",
        rule_class=MemoryUtilizationRule,
    ),
)


def get_rule_catalog() -> tuple[RuleDefinition, ...]:
    return RULE_CATALOG