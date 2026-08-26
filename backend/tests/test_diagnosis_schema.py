from app.schemas.diagnosis import Diagnosis


def test_diagnosis_schema() -> None:
    diagnosis = Diagnosis(
        case_id="CASE-001",
        root_cause="Interface congestion",
        supporting_evidence=[
            "Interface utilization is 96%",
            "Packet loss is present",
        ],
        confidence=0.92,
        recommended_actions=[
            "Investigate the traffic source",
            "Evaluate interface capacity",
        ],
        uncertainty=[
            "Traffic source has not yet been identified",
        ],
    )

    assert diagnosis.case_id == "CASE-001"
    assert diagnosis.confidence == 0.92
    assert diagnosis.requires_human_review is True