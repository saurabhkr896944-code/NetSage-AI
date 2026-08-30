import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import DiagnosisRecord
from app.schemas.diagnosis import Diagnosis


class DiagnosisRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, diagnosis: Diagnosis) -> DiagnosisRecord:
        record = DiagnosisRecord(
            case_id=diagnosis.case_id,
            root_cause=diagnosis.root_cause,
            supporting_evidence=json.dumps(
                diagnosis.supporting_evidence
            ),
            confidence=diagnosis.confidence,
            recommended_actions=json.dumps(
                diagnosis.recommended_actions
            ),
            uncertainty=json.dumps(
                diagnosis.uncertainty
            ),
            requires_human_review=(
                diagnosis.requires_human_review
            ),
        )

        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)

        return record

    def get_by_id(
        self,
        diagnosis_id: int,
    ) -> DiagnosisRecord | None:
        statement = select(DiagnosisRecord).where(
            DiagnosisRecord.id == diagnosis_id
        )

        return self.db.scalar(statement)

    def list_by_case(
        self,
        case_id: str,
    ) -> list[DiagnosisRecord]:
        statement = (
            select(DiagnosisRecord)
            .where(DiagnosisRecord.case_id == case_id)
            .order_by(DiagnosisRecord.created_at.desc())
        )

        return list(self.db.scalars(statement).all())