from app.schemas.evidence import EvidenceItem
from app.services.rule_engine import RuleEngine


EXPECTED_RULE_IDS = [
    f"RULE-{number:03d}"
    for number in range(1, 34)
]


def test_rule_engine_detects_high_interface_utilization() -> None:
    evidence = [
        EvidenceItem(
            source="SNMP",
            category="Interface",
            observation="Interface utilization",
            value="96%",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    assert len(findings) == 33

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-001"
    )

    assert finding.matched is True
    assert finding.severity == "high"


def test_rule_engine_detects_packet_loss() -> None:
    evidence = [
        EvidenceItem(
            source="Ping",
            category="Connectivity",
            observation="Packet loss",
            value="8%",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    assert len(findings) == 33

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-002"
    )

    assert finding.matched is True


def test_rule_engine_detects_high_latency() -> None:
    evidence = [
        EvidenceItem(
            source="Ping",
            category="Connectivity",
            observation="Latency",
            value="150 ms",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    assert len(findings) == 33

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-003"
    )

    assert finding.matched is True


def test_rule_engine_handles_normal_network_conditions() -> None:
    evidence = [
        EvidenceItem(
            source="SNMP",
            category="Interface",
            observation="Interface utilization",
            value="45%",
        ),
        EvidenceItem(
            source="Ping",
            category="Connectivity",
            observation="Packet loss",
            value="0%",
        ),
        EvidenceItem(
            source="Ping",
            category="Connectivity",
            observation="Latency",
            value="20 ms",
        ),
    ]

    findings = RuleEngine().evaluate(evidence)

    assert len(findings) == 33

    assert all(
        not finding.matched
        for finding in findings
    )


def test_rule_engine_detects_interface_down() -> None:
    evidence = [
        EvidenceItem(
            source="CLI",
            category="Interface",
            observation="Interface status",
            value="down",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    assert len(findings) == 33

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-004"
    )

    assert finding.matched is True
    assert finding.severity == "critical"


def test_rule_engine_detects_ospf_neighbor_issue() -> None:
    evidence = [
        EvidenceItem(
            source="CLI",
            category="Routing",
            observation="OSPF neighbor state",
            value="INIT",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    assert len(findings) == 33

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-005"
    )

    assert finding.matched is True


def test_rule_engine_detects_duplicate_ip() -> None:
    evidence = [
        EvidenceItem(
            source="CLI",
            category="Addressing",
            observation="Duplicate IP detected",
            value="true",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-011"
    )

    assert finding.matched is True
    assert finding.severity == "critical"


def test_rule_engine_detects_wrong_mask() -> None:
    evidence = [
        EvidenceItem(
            source="CLI",
            category="Addressing",
            observation="Subnet mask mismatch",
            value="incorrect",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-012"
    )

    assert finding.matched is True


def test_rule_engine_detects_gateway_mismatch() -> None:
    evidence = [
        EvidenceItem(
            source="CLI",
            category="Gateway",
            observation="Default gateway mismatch",
            value="incorrect",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-013"
    )

    assert finding.matched is True


def test_rule_engine_detects_missing_vlan() -> None:
    evidence = [
        EvidenceItem(
            source="CLI",
            category="VLAN",
            observation="Required VLAN missing",
            value="missing",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-014"
    )

    assert finding.matched is True


def test_rule_engine_detects_missing_route() -> None:
    evidence = [
        EvidenceItem(
            source="CLI",
            category="Routing",
            observation="Route to 10.10.20.0/24",
            value="missing",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-015"
    )

    assert finding.matched is True


def test_rule_engine_detects_trunk_failure() -> None:
    evidence = [
        EvidenceItem(
            source="CLI",
            category="Interface",
            observation="Trunk status",
            value="down",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-016"
    )

    assert finding.matched is True
    assert finding.severity == "high"


def test_rule_engine_detects_stp_topology_changes() -> None:
    evidence = [
        EvidenceItem(
            source="CLI",
            category="Switching",
            observation="STP topology changes",
            value="25",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-017"
    )

    assert finding.matched is True


def test_rule_engine_detects_stp_blocking() -> None:
    evidence = [
        EvidenceItem(
            source="CLI",
            category="Switching",
            observation="STP port state",
            value="blocking",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-018"
    )

    assert finding.matched is True


def test_rule_engine_detects_arp_failure() -> None:
    evidence = [
        EvidenceItem(
            source="CLI",
            category="Addressing",
            observation="ARP resolution",
            value="failed",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-019"
    )

    assert finding.matched is True


def test_rule_engine_detects_routing_loop() -> None:
    evidence = [
        EvidenceItem(
            source="Ping",
            category="Routing",
            observation="TTL exceeded",
            value="true",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-020"
    )

    assert finding.matched is True
    assert finding.severity == "critical"


def test_rule_engine_detects_incorrect_next_hop() -> None:
    evidence = [
        EvidenceItem(
            source="CLI",
            category="Routing",
            observation="Next-hop reachability",
            value="failed",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-021"
    )

    assert finding.matched is True


def test_rule_engine_detects_acl_blocking() -> None:
    evidence = [
        EvidenceItem(
            source="Firewall",
            category="Security",
            observation="ACL deny matches",
            value="true",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-022"
    )

    assert finding.matched is True


def test_rule_engine_detects_nat_failure() -> None:
    evidence = [
        EvidenceItem(
            source="CLI",
            category="NAT",
            observation="NAT translations",
            value="0",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-023"
    )

    assert finding.matched is True


def test_rule_engine_detects_mtu_mismatch() -> None:
    evidence = [
        EvidenceItem(
            source="CLI",
            category="Interface",
            observation="Path MTU mismatch",
            value="true",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-024"
    )

    assert finding.matched is True


def test_rule_engine_detects_interface_input_errors() -> None:
    evidence = [
        EvidenceItem(
            source="SNMP",
            category="Interface",
            observation="Input errors",
            value="1250",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-025"
    )

    assert finding.matched is True


def test_rule_engine_detects_interface_output_drops() -> None:
    evidence = [
        EvidenceItem(
            source="SNMP",
            category="Interface",
            observation="Output drops",
            value="1800",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-026"
    )

    assert finding.matched is True


def test_rule_engine_detects_link_flapping() -> None:
    evidence = [
        EvidenceItem(
            source="SNMP",
            category="Interface",
            observation="Link transitions",
            value="18",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-027"
    )

    assert finding.matched is True


def test_rule_engine_detects_missing_default_route() -> None:
    evidence = [
        EvidenceItem(
            source="CLI",
            category="Routing",
            observation="Default route",
            value="missing",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-028"
    )

    assert finding.matched is True


def test_rule_engine_detects_ntp_failure() -> None:
    evidence = [
        EvidenceItem(
            source="NTP",
            category="Management",
            observation="NTP synchronization",
            value="failed",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-029"
    )

    assert finding.matched is True


def test_rule_engine_detects_syslog_failure() -> None:
    evidence = [
        EvidenceItem(
            source="Syslog",
            category="Management",
            observation="Syslog delivery",
            value="failed",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-030"
    )

    assert finding.matched is True


def test_rule_engine_detects_snmp_failure() -> None:
    evidence = [
        EvidenceItem(
            source="SNMP",
            category="Management",
            observation="SNMP polling",
            value="failed",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-031"
    )

    assert finding.matched is True


def test_rule_engine_detects_wireless_authentication_failure() -> None:
    evidence = [
        EvidenceItem(
            source="WLAN",
            category="Wireless",
            observation="802.1X authentication status",
            value="failed",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-032"
    )

    assert finding.matched is True


def test_rule_engine_detects_wireless_channel_interference() -> None:
    evidence = [
        EvidenceItem(
            source="Telemetry",
            category="Wireless",
            observation="Channel utilization",
            value="92%",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    finding = next(
        item
        for item in findings
        if item.rule_id == "RULE-033"
    )

    assert finding.matched is True


def test_rule_engine_returns_all_catalog_rules() -> None:
    findings = RuleEngine().evaluate([])

    assert len(findings) == 33

    rule_ids = [
        finding.rule_id
        for finding in findings
    ]

    assert rule_ids == EXPECTED_RULE_IDS