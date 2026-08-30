from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.db.database import Base
from app.db.models import DiagnosisRecord
from app.repositories.review_repository import ReviewRepository
from app.schemas.review import ReviewRequest


def create_test_session() -> Session:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(engine)

    return Session(engine)


def create_test_diagnosis(db: Session) -> DiagnosisRecord:
    record = DiagnosisRecord(
        case_id="CASE-001",
        root_cause="Interface congestion",
        supporting_evidence='["Interface utilization: 96%"]',
        confidence=0.9,
        recommended_actions='["Investigate traffic source."]',
        uncertainty='["Further validation is recommended."]',
        requires_human_review=True,
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return record


def test_review_repository_creates_review() -> None:
    db = create_test_session()

    diagnosis = create_test_diagnosis(db)

    repository = ReviewRepository(db)

    review = ReviewRequest(
        approved=True,
        notes="Root cause confirmed.",
    )

    record = repository.create(
        diagnosis.id,
        review,
    )

    assert record.id is not None
    assert record.diagnosis_id == diagnosis.id
    assert record.approved is True
    assert record.notes == "Root cause confirmed."
    assert record.reviewed_at is not None

    db.close()


def test_review_repository_gets_latest_review() -> None:
    db = create_test_session()

    diagnosis = create_test_diagnosis(db)

    repository = ReviewRepository(db)

    repository.create(
        diagnosis.id,
        ReviewRequest(
            approved=False,
            notes="Needs more evidence.",
        ),
    )

    latest = repository.create(
        diagnosis.id,
        ReviewRequest(
            approved=True,
            notes="Confirmed after validation.",
        ),
    )

    result = repository.get_by_diagnosis_id(
        diagnosis.id
    )

    assert result is not None
    assert result.id == latest.id
    assert result.diagnosis_id == diagnosis.id
    assert result.approved is True
    assert result.notes == "Confirmed after validation."

    db.close()


def test_review_repository_returns_none_for_unreviewed_diagnosis() -> None:
    db = create_test_session()

    diagnosis = create_test_diagnosis(db)

    repository = ReviewRepository(db)

    result = repository.get_by_diagnosis_id(
        diagnosis.id
    )

    assert result is None

    db.close()