import json

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.repositories.diagnosis_repository import DiagnosisRepository
from app.repositories.review_repository import ReviewRepository
from app.schemas.diagnosis import Diagnosis
from app.schemas.diagnosis_request import DiagnosisRequest
from app.schemas.review import ReviewRequest, ReviewResponse
from app.services.ai.diagnosis_orchestrator import diagnose_case
from app.services.ai.providers.openai_provider import (
    LLMProviderError,
    OpenAIProvider,
)
from app.services.case_loader import load_cases
from pathlib import Path
from app.services.evidence_ingestion import (
    EvidenceIngestionError,
    ingest_evidence,
)


CASE_DATASET = Path(__file__).resolve().parents[4] / "data" / "cases" / "cases.csv"

router = APIRouter(
    prefix="/diagnose",
    tags=["Diagnosis"],
)


def get_case_by_id(case_id: str):
    cases = load_cases(CASE_DATASET)

    for case in cases:
        if case.case_id == case_id:
            return case

    return None


def record_to_diagnosis(record) -> Diagnosis:
    return Diagnosis(
        diagnosis_id=record.id,
        case_id=record.case_id,
        root_cause=record.root_cause,
        supporting_evidence=json.loads(
            record.supporting_evidence
        ),
        confidence=record.confidence,
        recommended_actions=json.loads(
            record.recommended_actions
        ),
        uncertainty=json.loads(
            record.uncertainty
        ),
        requires_human_review=(
            record.requires_human_review
        ),
    )


def record_to_review(record) -> ReviewResponse:
    return ReviewResponse(
        diagnosis_id=record.diagnosis_id,
        approved=record.approved,
        notes=record.notes,
        reviewed_at=record.reviewed_at,
    )


@router.post(
    "",
    response_model=Diagnosis,
)
def diagnose(
    request: DiagnosisRequest,
    db: Session = Depends(get_db),
) -> Diagnosis:
    case = get_case_by_id(request.case_id)

    if case is None:
        raise HTTPException(
            status_code=404,
            detail=f"Case not found: {request.case_id}",
        )

    try:
        evidence = ingest_evidence(
            [
                item.model_dump(mode="json")
                for item in request.evidence
            ]
        )
    except EvidenceIngestionError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc

    provider = OpenAIProvider()

    try:
        diagnosis = diagnose_case(
            provider,
            case,
            evidence,
        )
    except LLMProviderError as exc:
        raise HTTPException(
            status_code=503,
            detail=(
                "AI diagnosis service is temporarily unavailable."
            ),
        ) from exc

    repository = DiagnosisRepository(db)

    record = repository.create(diagnosis)

    return diagnosis.model_copy(
        update={
            "diagnosis_id": record.id,
        }
    )


@router.get(
    "/case/{case_id}",
    response_model=list[Diagnosis],
)
def get_case_diagnoses(
    case_id: str,
    db: Session = Depends(get_db),
) -> list[Diagnosis]:
    case = get_case_by_id(case_id)

    if case is None:
        raise HTTPException(
            status_code=404,
            detail=f"Case not found: {case_id}",
        )

    repository = DiagnosisRepository(db)

    records = repository.list_by_case(case_id)

    return [
        record_to_diagnosis(record)
        for record in records
    ]


@router.get(
    "/{diagnosis_id}",
    response_model=Diagnosis,
)
def get_diagnosis(
    diagnosis_id: int,
    db: Session = Depends(get_db),
) -> Diagnosis:
    repository = DiagnosisRepository(db)

    record = repository.get_by_id(
        diagnosis_id
    )

    if record is None:
        raise HTTPException(
            status_code=404,
            detail=(
                f"Diagnosis not found: {diagnosis_id}"
            ),
        )

    return record_to_diagnosis(record)


@router.post(
    "/{diagnosis_id}/review",
    response_model=ReviewResponse,
    status_code=201,
)
def review_diagnosis(
    diagnosis_id: int,
    request: ReviewRequest,
    db: Session = Depends(get_db),
) -> ReviewResponse:
    diagnosis_repository = DiagnosisRepository(db)

    diagnosis = diagnosis_repository.get_by_id(
        diagnosis_id
    )

    if diagnosis is None:
        raise HTTPException(
            status_code=404,
            detail=(
                f"Diagnosis not found: {diagnosis_id}"
            ),
        )

    review_repository = ReviewRepository(db)

    review = review_repository.create(
        diagnosis_id,
        request,
    )

    return record_to_review(review)


@router.get(
    "/{diagnosis_id}/review",
    response_model=ReviewResponse,
)
def get_diagnosis_review(
    diagnosis_id: int,
    db: Session = Depends(get_db),
) -> ReviewResponse:
    diagnosis_repository = DiagnosisRepository(db)

    diagnosis = diagnosis_repository.get_by_id(
        diagnosis_id
    )

    if diagnosis is None:
        raise HTTPException(
            status_code=404,
            detail=(
                f"Diagnosis not found: {diagnosis_id}"
            ),
        )

    review_repository = ReviewRepository(db)

    review = review_repository.get_by_diagnosis_id(
        diagnosis_id
    )

    if review is None:
        raise HTTPException(
            status_code=404,
            detail=(
                "Review not found for diagnosis: "
                f"{diagnosis_id}"
            ),
        )

    return record_to_review(review)


