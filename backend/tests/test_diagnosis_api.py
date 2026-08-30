from unittest.mock import patch

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.db.database import Base, get_db
from app.db.models import DiagnosisRecord, ReviewRecord
from app.main import app


client = TestClient(app)


def test_diagnosis_endpoint_rejects_unknown_case() -> None:
    response = client.post(
        "/api/v1/diagnose",
        json={
            "case_id": "CASE-999",
            "evidence": [
                {
                    "source": "SNMP",
                    "category": "Interface",
                    "observation": "Interface utilization",
                    "value": "96%",
                }
            ],
        },
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Case not found: CASE-999"


def test_diagnosis_endpoint_validates_request() -> None:
    response = client.post(
        "/api/v1/diagnose",
        json={
            "case_id": "",
            "evidence": [],
        },
    )

    assert response.status_code == 422


def test_diagnosis_endpoint_returns_diagnosis() -> None:
    with patch(
        "app.api.v1.diagnosis.OpenAIProvider"
    ) as mock_provider:
        mock_provider.return_value.generate.return_value = """
        {
            "case_id": "CASE-001",
            "root_cause": "Interface congestion",
            "supporting_evidence": [
                "Interface utilization: 96%"
            ],
            "confidence": 0.9,
            "recommended_actions": [
                "Investigate traffic source."
            ],
            "uncertainty": [
                "Traffic source has not yet been identified."
            ],
            "requires_human_review": true
        }
        """

        response = client.post(
            "/api/v1/diagnose",
            json={
                "case_id": "CASE-001",
                "evidence": [
                    {
                        "source": "SNMP",
                        "category": "Interface",
                        "observation": "Interface utilization",
                        "value": "96%",
                    }
                ],
            },
        )

    assert response.status_code == 200

    body = response.json()

    assert body["case_id"] == "CASE-001"
    assert body["root_cause"] == "Interface congestion"
    assert body["confidence"] == 0.9
    assert body["requires_human_review"] is True


def test_diagnosis_endpoint_falls_back_on_llm_failure() -> None:
    from app.services.ai.providers.openai_provider import (
        LLMProviderError,
    )

    with patch(
        "app.api.v1.diagnosis.OpenAIProvider"
    ) as mock_provider:
        mock_provider.return_value.generate.side_effect = (
            LLMProviderError(
                "The LLM provider failed to generate a response."
            )
        )

        response = client.post(
            "/api/v1/diagnose",
            json={
                "case_id": "CASE-001",
                "evidence": [
                    {
                        "source": "SNMP",
                        "category": "Interface",
                        "observation": "Interface utilization",
                        "value": "96%",
                    }
                ],
            },
        )

    assert response.status_code == 200

    body = response.json()

    assert body["case_id"] == "CASE-001"
    assert body["root_cause"]
    assert body["confidence"] == 0.8
    assert body["requires_human_review"] is True
    assert len(body["supporting_evidence"]) >= 1
    assert len(body["recommended_actions"]) >= 1


def test_diagnosis_endpoint_persists_diagnosis() -> None:
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(test_engine)

    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    def override_get_db():
        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with patch(
            "app.api.v1.diagnosis.OpenAIProvider"
        ) as mock_provider:
            mock_provider.return_value.generate.return_value = """
            {
                "case_id": "CASE-001",
                "root_cause": "Interface congestion",
                "supporting_evidence": [
                    "Interface utilization: 96%"
                ],
                "confidence": 0.9,
                "recommended_actions": [
                    "Investigate traffic source."
                ],
                "uncertainty": [
                    "Traffic source has not yet been identified."
                ],
                "requires_human_review": true
            }
            """

            response = client.post(
                "/api/v1/diagnose",
                json={
                    "case_id": "CASE-001",
                    "evidence": [
                        {
                            "source": "SNMP",
                            "category": "Interface",
                            "observation": "Interface utilization",
                            "value": "96%",
                        }
                    ],
                },
            )

        assert response.status_code == 200

        with Session(test_engine) as db:
            records = list(
                db.query(DiagnosisRecord)
                .filter(
                    DiagnosisRecord.case_id == "CASE-001"
                )
                .all()
            )

        assert len(records) == 1

        record = records[0]

        assert record.case_id == "CASE-001"
        assert record.root_cause == "Interface congestion"
        assert record.confidence == 0.9
        assert record.requires_human_review is True

    finally:
        app.dependency_overrides.pop(
            get_db,
            None,
        )

        test_engine.dispose()


def test_diagnosis_endpoint_gets_persisted_diagnosis() -> None:
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(test_engine)

    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    def override_get_db():
        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with Session(test_engine) as db:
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

            diagnosis_id = record.id

        response = client.get(
            f"/api/v1/diagnose/{diagnosis_id}"
        )

        assert response.status_code == 200

        body = response.json()

        assert body["case_id"] == "CASE-001"
        assert body["root_cause"] == "Interface congestion"
        assert body["supporting_evidence"] == [
            "Interface utilization: 96%"
        ]
        assert body["confidence"] == 0.9

    finally:
        app.dependency_overrides.pop(
            get_db,
            None,
        )

        test_engine.dispose()


def test_diagnosis_endpoint_returns_404_for_unknown_diagnosis() -> None:
    response = client.get(
        "/api/v1/diagnose/999999"
    )

    assert response.status_code == 404

    assert response.json() == {
        "detail": "Diagnosis not found: 999999"
    }


def test_review_endpoint_creates_review() -> None:
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(test_engine)

    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    def override_get_db():
        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with Session(test_engine) as db:
            diagnosis = DiagnosisRecord(
                case_id="CASE-001",
                root_cause="Interface congestion",
                supporting_evidence='["Interface utilization: 96%"]',
                confidence=0.9,
                recommended_actions='["Investigate traffic source."]',
                uncertainty='["Further validation is recommended."]',
                requires_human_review=True,
            )

            db.add(diagnosis)
            db.commit()
            db.refresh(diagnosis)

            diagnosis_id = diagnosis.id

        response = client.post(
            f"/api/v1/diagnose/{diagnosis_id}/review",
            json={
                "approved": True,
                "notes": "Root cause confirmed.",
            },
        )

        assert response.status_code == 201

        body = response.json()

        assert body["diagnosis_id"] == diagnosis_id
        assert body["approved"] is True
        assert body["notes"] == "Root cause confirmed."
        assert body["reviewed_at"] is not None

    finally:
        app.dependency_overrides.pop(
            get_db,
            None,
        )

        test_engine.dispose()


def test_review_endpoint_returns_404_for_unknown_diagnosis() -> None:
    response = client.post(
        "/api/v1/diagnose/999999/review",
        json={
            "approved": True,
            "notes": "Diagnosis confirmed.",
        },
    )

    assert response.status_code == 404

    assert response.json() == {
        "detail": "Diagnosis not found: 999999"
    }


def test_review_endpoint_validates_request() -> None:
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(test_engine)

    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    def override_get_db():
        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with Session(test_engine) as db:
            diagnosis = DiagnosisRecord(
                case_id="CASE-001",
                root_cause="Interface congestion",
                supporting_evidence='["Interface utilization: 96%"]',
                confidence=0.9,
                recommended_actions='["Investigate traffic source."]',
                uncertainty='["Further validation is recommended."]',
                requires_human_review=True,
            )

            db.add(diagnosis)
            db.commit()
            db.refresh(diagnosis)

            diagnosis_id = diagnosis.id

        response = client.post(
            f"/api/v1/diagnose/{diagnosis_id}/review",
            json={
                "approved": "not-a-boolean",
                "notes": "Invalid review.",
            },
        )

        assert response.status_code == 422

    finally:
        app.dependency_overrides.pop(
            get_db,
            None,
        )

        test_engine.dispose()


def test_review_endpoint_gets_review() -> None:
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(test_engine)

    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    def override_get_db():
        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with Session(test_engine) as db:
            diagnosis = DiagnosisRecord(
                case_id="CASE-001",
                root_cause="Interface congestion",
                supporting_evidence='["Interface utilization: 96%"]',
                confidence=0.9,
                recommended_actions='["Investigate traffic source."]',
                uncertainty='["Further validation is recommended."]',
                requires_human_review=True,
            )

            db.add(diagnosis)
            db.commit()
            db.refresh(diagnosis)

            review = ReviewRecord(
                diagnosis_id=diagnosis.id,
                approved=True,
                notes="Root cause confirmed.",
            )

            db.add(review)
            db.commit()
            db.refresh(review)

            diagnosis_id = diagnosis.id

        response = client.get(
            f"/api/v1/diagnose/{diagnosis_id}/review"
        )

        assert response.status_code == 200

        body = response.json()

        assert body["diagnosis_id"] == diagnosis_id
        assert body["approved"] is True
        assert body["notes"] == "Root cause confirmed."
        assert body["reviewed_at"] is not None

    finally:
        app.dependency_overrides.pop(
            get_db,
            None,
        )

        test_engine.dispose()


def test_review_endpoint_returns_404_when_review_does_not_exist() -> None:
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(test_engine)

    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autoflush=False,
        autocommit=False,
    )

    def override_get_db():
        db = TestingSessionLocal()

        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db

    try:
        with Session(test_engine) as db:
            diagnosis = DiagnosisRecord(
                case_id="CASE-001",
                root_cause="Interface congestion",
                supporting_evidence='["Interface utilization: 96%"]',
                confidence=0.9,
                recommended_actions='["Investigate traffic source."]',
                uncertainty='["Further validation is recommended."]',
                requires_human_review=True,
            )

            db.add(diagnosis)
            db.commit()
            db.refresh(diagnosis)

            diagnosis_id = diagnosis.id

        response = client.get(
            f"/api/v1/diagnose/{diagnosis_id}/review"
        )

        assert response.status_code == 404

        assert response.json() == {
            "detail": (
                f"Review not found for diagnosis: {diagnosis_id}"
            )
        }

    finally:
        app.dependency_overrides.pop(
            get_db,
            None,
        )

        test_engine.dispose()