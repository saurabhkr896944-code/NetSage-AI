from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.database import Base
from app.repositories.diagnosis_repository import (
    DiagnosisRepository,
)
from app.schemas.diagnosis import Diagnosis


def create_test_session() -> Session:
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
    )

    Base.metadata.create_all(engine)

    return Session(engine)


def create_test_diagnosis(
    case_id: str = "CASE-001",
) -> Diagnosis:
    return Diagnosis(
        case_id=case_id,
        root_cause="Interface congestion",
        supporting_evidence=[
            "Interface utilization: 96%"
        ],
        confidence=0.9,
        recommended_actions=[
            "Investigate traffic source."
        ],
        uncertainty=[
            "Traffic source has not been identified."
        ],
        requires_human_review=True,
    )


def test_repository_creates_diagnosis() -> None:
    db = create_test_session()

    repository = DiagnosisRepository(db)

    diagnosis = create_test_diagnosis()

    record = repository.create(diagnosis)

    assert record.id is not None
    assert record.case_id == "CASE-001"
    assert record.root_cause == "Interface congestion"
    assert record.confidence == 0.9

    db.close()


def test_repository_gets_diagnosis_by_id() -> None:
    db = create_test_session()

    repository = DiagnosisRepository(db)

    created = repository.create(
        create_test_diagnosis()
    )

    result = repository.get_by_id(created.id)

    assert result is not None
    assert result.id == created.id
    assert result.case_id == "CASE-001"

    db.close()


def test_repository_lists_diagnoses_by_case() -> None:
    db = create_test_session()

    repository = DiagnosisRepository(db)

    repository.create(
        create_test_diagnosis("CASE-001")
    )

    repository.create(
        create_test_diagnosis("CASE-001")
    )

    repository.create(
        create_test_diagnosis("CASE-002")
    )

    results = repository.list_by_case("CASE-001")

    assert len(results) == 2
    assert all(
        record.case_id == "CASE-001"
        for record in results
    )

    db.close()