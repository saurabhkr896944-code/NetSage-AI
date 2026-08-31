import csv
from pathlib import Path

path = Path("data/cases/cases.csv")

with path.open("r", encoding="utf-8", newline="") as f:
    rows = list(csv.DictReader(f))

metadata = {
    "CASE-001": ("Layer 1", "Interface utilization", "high"),
    "CASE-002": ("Layer 1", "Packet loss", "high"),
    "CASE-003": ("Layer 3", "Latency and path performance", "medium"),
    "CASE-004": ("Layer 1", "Interface state", "critical"),
    "CASE-005": ("Layer 3", "OSPF adjacency", "high"),
    "CASE-006": ("Layer 7", "DNS resolution", "high"),
    "CASE-007": ("Layer 7", "DHCP address assignment", "high"),
    "CASE-008": ("Layer 3", "BGP peering", "critical"),
    "CASE-009": ("Layer 3", "Device CPU utilization", "high"),
    "CASE-010": ("Layer 3", "Device memory utilization", "high"),
    "CASE-011": ("Layer 2", "VLAN assignment", "high"),
    "CASE-012": ("Layer 2", "802.1Q trunking", "high"),
    "CASE-013": ("Layer 2", "STP topology", "medium"),
    "CASE-014": ("Layer 2", "STP path selection", "medium"),
    "CASE-015": ("Layer 2", "ARP resolution", "high"),
    "CASE-016": ("Layer 3", "IP addressing", "critical"),
    "CASE-017": ("Layer 3", "Default gateway", "high"),
    "CASE-018": ("Layer 3", "Static routing", "high"),
    "CASE-019": ("Layer 3", "Routing loop prevention", "critical"),
    "CASE-020": ("Layer 3", "Next-hop routing", "high"),
    "CASE-021": ("Layer 3", "Access control", "high"),
    "CASE-022": ("Layer 3", "NAT translation", "high"),
    "CASE-023": ("Layer 3", "MTU and fragmentation", "medium"),
    "CASE-024": ("Layer 1", "Interface input errors", "high"),
    "CASE-025": ("Layer 2", "Interface output drops", "high"),
    "CASE-026": ("Layer 1", "Physical link stability", "high"),
    "CASE-027": ("Layer 3", "Default routing", "high"),
    "CASE-028": ("Layer 7", "NTP synchronization", "medium"),
    "CASE-029": ("Layer 7", "Syslog delivery", "medium"),
    "CASE-030": ("Layer 7", "SNMP monitoring", "medium"),
}

for row in rows:
    layer, concept, severity = metadata[row["case_id"]]
    row["osi_layer"] = layer
    row["concept"] = concept
    row["severity"] = severity

rows.extend([
    {
        "case_id": "CASE-031",
        "title": "Wireless client authentication failure",
        "device_type": "wireless-controller",
        "symptoms": "Client cannot join WLAN;Authentication repeatedly fails",
        "evidence": "802.1X authentication status: failed",
        "rule_ids": "",
        "expected_root_cause": "Wireless authentication or RADIUS configuration failure",
        "expected_action": "Verify WLAN security settings RADIUS reachability authentication policy credentials and client configuration",
        "osi_layer": "Layer 7",
        "concept": "WLAN authentication",
        "severity": "high",
    },
    {
        "case_id": "CASE-032",
        "title": "Wireless channel interference",
        "device_type": "access-point",
        "symptoms": "Low wireless throughput;Intermittent client connectivity",
        "evidence": "Channel utilization: 91%",
        "rule_ids": "",
        "expected_root_cause": "RF channel interference or congestion",
        "expected_action": "Inspect RF utilization neighboring access points channel assignment interference sources and radio configuration",
        "osi_layer": "Layer 1",
        "concept": "RF interference and channel utilization",
        "severity": "high",
    },
])

fieldnames = [
    "case_id",
    "title",
    "device_type",
    "symptoms",
    "evidence",
    "rule_ids",
    "expected_root_cause",
    "expected_action",
    "osi_layer",
    "concept",
    "severity",
]

with path.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print(f"Updated dataset: {len(rows)} cases")
