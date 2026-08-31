from pathlib import Path

from fastapi import APIRouter, HTTPException

from app.schemas.case import TroubleshootingCase
from app.services.case_loader import load_cases


router = APIRouter(
    prefix="/cases",
    tags=["Cases"],
)


CASE_DATASET_PATH = (
    Path(__file__).resolve().parents[4]
    / "data"
    / "cases"
    / "cases.csv"
)


@router.get(
    "",
    response_model=list[TroubleshootingCase],
)
def get_cases() -> list[TroubleshootingCase]:
    """
    Return all troubleshooting cases from the case dataset.
    """

    try:
        return load_cases(CASE_DATASET_PATH)

    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=500,
            detail="Troubleshooting case dataset is unavailable.",
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Invalid troubleshooting case dataset: {exc}",
        ) from exc