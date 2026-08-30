from app.db.database import Base, engine, init_db
from app.db.models import DiagnosisRecord


def test_database_engine_uses_sqlite() -> None:
    assert engine.url.get_backend_name() == "sqlite"


def test_diagnosis_record_is_registered() -> None:
    assert DiagnosisRecord.__tablename__ == "diagnoses"

    assert DiagnosisRecord.__table__ in Base.metadata.tables.values()


def test_database_initialization() -> None:
    init_db()

    assert "diagnoses" in Base.metadata.tables