from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import ReviewRecord
from app.schemas.review import ReviewRequest


class ReviewRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        diagnosis_id: int,
        review: ReviewRequest,
    ) -> ReviewRecord:
        record = ReviewRecord(
            diagnosis_id=diagnosis_id,
            approved=review.approved,
            notes=review.notes,
        )

        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)

        return record

    def get_by_diagnosis_id(
        self,
        diagnosis_id: int,
    ) -> ReviewRecord | None:
        statement = (
            select(ReviewRecord)
            .where(
                ReviewRecord.diagnosis_id == diagnosis_id
            )
            .order_by(ReviewRecord.reviewed_at.desc())
        )

        return self.db.scalars(statement).first()