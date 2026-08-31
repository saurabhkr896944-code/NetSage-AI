from dataclasses import dataclass

from app.services.rules.acl_blocking import AclBlockingRule
from app.services.rules.arp_resolution import ArpResolutionRule
from app.services.rules.base import Rule
from app.services.rules.bgp_neighbor import BgpNeighborRule
from app.services.rules.cpu_utilization import CpuUtilizationRule
from app.services.rules.default_route import DefaultRouteRule
from app.services.rules.dhcp import DhcpRule
from app.services.rules.dns_resolution import DnsResolutionRule
from app.services.rules.duplicate_ip import DuplicateIpRule
from app.services.rules.gateway_mismatch import GatewayMismatchRule
from app.services.rules.interface_input_errors import (
    InterfaceInputErrorsRule,
)
from app.services.rules.interface_output_drops import (
    InterfaceOutputDropsRule,
)
from app.services.rules.interface_status import InterfaceStatusRule
from app.services.rules.interface_utilization import (
    InterfaceUtilizationRule,
)
from app.services.rules.latency import HighLatencyRule
from app.services.rules.link_flapping import LinkFlappingRule
from app.services.rules.memory_utilization import MemoryUtilizationRule
from app.services.rules.missing_route import MissingRouteRule
from app.services.rules.missing_vlan import MissingVlanRule
from app.services.rules.mtu_mismatch import MtuMismatchRule
from app.services.rules.nat_translation import NatTranslationRule
from app.services.rules.next_hop import NextHopRule
from app.services.rules.ntp_sync import NtpSynchronizationRule
from app.services.rules.ospf_neighbor import OspfNeighborRule
from app.services.rules.packet_loss import PacketLossRule
from app.services.rules.routing_loop import RoutingLoopRule
from app.services.rules.snmp_monitoring import SnmpMonitoringRule
from app.services.rules.stp_blocking import StpBlockingRule
from app.services.rules.stp_topology import StpTopologyRule
from app.services.rules.syslog_delivery import SyslogDeliveryRule
from app.services.rules.trunk_status import TrunkStatusRule
from app.services.rules.wireless_authentication import (
    WirelessAuthenticationRule,
)
from app.services.rules.wireless_channel import WirelessChannelRule
from app.services.rules.wrong_mask import WrongMaskRule


@dataclass(frozen=True)
class RuleDefinition:
    rule_id: str
    name: str
    category: str
    severity: str
    rule_class: type[Rule]


RULE_CATALOG: tuple[RuleDefinition, ...] = (
    RuleDefinition("RULE-001", "High Interface Utilization", "Interface", "high", InterfaceUtilizationRule),
    RuleDefinition("RULE-002", "Packet Loss", "Connectivity", "high", PacketLossRule),
    RuleDefinition("RULE-003", "High Latency", "Connectivity", "medium", HighLatencyRule),
    RuleDefinition("RULE-004", "Interface Down", "Interface", "critical", InterfaceStatusRule),
    RuleDefinition("RULE-005", "OSPF Neighbor Issue", "Routing", "high", OspfNeighborRule),
    RuleDefinition("RULE-006", "DNS Resolution Failure", "DNS", "high", DnsResolutionRule),
    RuleDefinition("RULE-007", "DHCP Failure", "DHCP", "high", DhcpRule),
    RuleDefinition("RULE-008", "BGP Neighbor Issue", "Routing", "critical", BgpNeighborRule),
    RuleDefinition("RULE-009", "High CPU Utilization", "Device", "high", CpuUtilizationRule),
    RuleDefinition("RULE-010", "High Memory Utilization", "Device", "high", MemoryUtilizationRule),
    RuleDefinition("RULE-011", "Duplicate IP Address", "Addressing", "critical", DuplicateIpRule),
    RuleDefinition("RULE-012", "Incorrect Subnet Mask", "Addressing", "high", WrongMaskRule),
    RuleDefinition("RULE-013", "Gateway Mismatch", "Gateway", "high", GatewayMismatchRule),
    RuleDefinition("RULE-014", "Missing VLAN", "VLAN", "high", MissingVlanRule),
    RuleDefinition("RULE-015", "Missing Route", "Routing", "high", MissingRouteRule),
    RuleDefinition("RULE-016", "802.1Q Trunk Failure", "Switching", "high", TrunkStatusRule),
    RuleDefinition("RULE-017", "STP Topology Change", "Switching", "medium", StpTopologyRule),
    RuleDefinition("RULE-018", "STP Blocking Path", "Switching", "medium", StpBlockingRule),
    RuleDefinition("RULE-019", "ARP Resolution Failure", "Addressing", "high", ArpResolutionRule),
    RuleDefinition("RULE-020", "Routing Loop", "Routing", "critical", RoutingLoopRule),
    RuleDefinition("RULE-021", "Incorrect Next Hop", "Routing", "high", NextHopRule),
    RuleDefinition("RULE-022", "ACL Blocking Traffic", "Security", "high", AclBlockingRule),
    RuleDefinition("RULE-023", "NAT Translation Failure", "NAT", "high", NatTranslationRule),
    RuleDefinition("RULE-024", "MTU Mismatch", "Interface", "medium", MtuMismatchRule),
    RuleDefinition("RULE-025", "Interface Input Errors", "Interface", "high", InterfaceInputErrorsRule),
    RuleDefinition("RULE-026", "Interface Output Drops", "Interface", "high", InterfaceOutputDropsRule),
    RuleDefinition("RULE-027", "Link Flapping", "Interface", "high", LinkFlappingRule),
    RuleDefinition("RULE-028", "Missing Default Route", "Routing", "high", DefaultRouteRule),
    RuleDefinition("RULE-029", "NTP Synchronization Failure", "Management", "medium", NtpSynchronizationRule),
    RuleDefinition("RULE-030", "Syslog Delivery Failure", "Management", "medium", SyslogDeliveryRule),
    RuleDefinition("RULE-031", "SNMP Monitoring Failure", "Management", "medium", SnmpMonitoringRule),
    RuleDefinition("RULE-032", "Wireless Authentication Failure", "Wireless", "high", WirelessAuthenticationRule),
    RuleDefinition("RULE-033", "Wireless Channel Interference", "Wireless", "high", WirelessChannelRule),
)


def get_rule_catalog() -> tuple[RuleDefinition, ...]:
    return RULE_CATALOG