from app.schemas.case import TroubleshootingCase


def test_troubleshooting_case_schema() -> None:
    case = TroubleshootingCase(
        case_id="CASE-001",
        title="High interface utilization",
        symptoms=["Packet loss", "High utilization"],
        device_type="router",
        evidence={
            "interface": "GigabitEthernet0/1",
            "utilization": "96%",
        },
        expected_root_cause="Interface congestion",
        expected_action="Investigate traffic source and capacity",
    )

    assert case.case_id == "CASE-001"
    assert case.device_type == "router"
    assert len(case.symptoms) == 2