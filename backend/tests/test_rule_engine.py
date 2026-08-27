from app.schemas.evidence import EvidenceItem
from app.services.rule_engine import RuleEngine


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

    assert len(findings) == 10

    interface_utilization = next(
        finding
        for finding in findings
        if finding.rule_id == "RULE-001"
    )

    assert interface_utilization.matched is True
    assert interface_utilization.severity == "high"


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

    assert len(findings) == 10

    packet_loss = next(
        finding
        for finding in findings
        if finding.rule_id == "RULE-002"
    )

    assert packet_loss.matched is True
    assert packet_loss.severity == "high"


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

    assert len(findings) == 10

    latency = next(
        finding
        for finding in findings
        if finding.rule_id == "RULE-003"
    )

    assert latency.matched is True
    assert latency.severity == "medium"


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

    assert len(findings) == 10
    assert all(finding.matched is False for finding in findings)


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

    assert len(findings) == 10

    interface_status = next(
        finding
        for finding in findings
        if finding.rule_id == "RULE-004"
    )

    assert interface_status.matched is True
    assert interface_status.severity == "critical"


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

    assert len(findings) == 10

    ospf = next(
        finding
        for finding in findings
        if finding.rule_id == "RULE-005"
    )

    assert ospf.matched is True
    assert ospf.severity == "high"


def test_rule_engine_detects_dns_resolution_failure() -> None:
    evidence = [
        EvidenceItem(
            source="DNS",
            category="DNS",
            observation="Resolution status",
            value="failed",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    dns = next(
        finding
        for finding in findings
        if finding.rule_id == "RULE-006"
    )

    assert dns.matched is True
    assert dns.severity == "high"


def test_rule_engine_detects_dhcp_failure() -> None:
    evidence = [
        EvidenceItem(
            source="DHCP",
            category="DHCP",
            observation="Lease status",
            value="failed",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    dhcp = next(
        finding
        for finding in findings
        if finding.rule_id == "RULE-007"
    )

    assert dhcp.matched is True
    assert dhcp.severity == "high"


def test_rule_engine_detects_bgp_neighbor_issue() -> None:
    evidence = [
        EvidenceItem(
            source="CLI",
            category="Routing",
            observation="BGP neighbor state",
            value="Active",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    bgp = next(
        finding
        for finding in findings
        if finding.rule_id == "RULE-008"
    )

    assert bgp.matched is True
    assert bgp.severity == "critical"


def test_rule_engine_detects_high_cpu() -> None:
    evidence = [
        EvidenceItem(
            source="SNMP",
            category="Device",
            observation="CPU utilization",
            value="92%",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    cpu = next(
        finding
        for finding in findings
        if finding.rule_id == "RULE-009"
    )

    assert cpu.matched is True
    assert cpu.severity == "high"


def test_rule_engine_detects_high_memory() -> None:
    evidence = [
        EvidenceItem(
            source="SNMP",
            category="Device",
            observation="Memory utilization",
            value="91%",
        )
    ]

    findings = RuleEngine().evaluate(evidence)

    memory = next(
        finding
        for finding in findings
        if finding.rule_id == "RULE-010"
    )

    assert memory.matched is True
    assert memory.severity == "high"