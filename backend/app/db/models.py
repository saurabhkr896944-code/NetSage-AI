from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.database import Base


class DiagnosisRecord(Base):
    __tablename__ = "diagnoses"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    case_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True,
    )

    root_cause: Mapped[str] = mapped_column(
        String(500),
        nullable=False,
    )

    supporting_evidence: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    confidence: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    recommended_actions: Mapped[str] = mapped_column(
        Text,
        nullable=False,
    )

    uncertainty: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        default="[]",
    )

    requires_human_review: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

class ReviewRecord(Base):
    __tablename__ = "diagnosis_reviews"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    diagnosis_id: Mapped[int] = mapped_column(
        ForeignKey("diagnoses.id"),
        nullable=False,
        index=True,
    )

    approved: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
    )

    notes: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
    )

    reviewed_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )