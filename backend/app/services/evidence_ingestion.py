from collections.abc import Iterable

from app.schemas.evidence import EvidenceItem


class EvidenceIngestionError(ValueError):
    """Raised when evidence cannot be ingested safely."""


def ingest_evidence(
    raw_evidence: Iterable[dict],
) -> list[EvidenceItem]:
    if raw_evidence is None:
        raise EvidenceIngestionError(
            "Evidence input cannot be None."
        )

    evidence_items: list[EvidenceItem] = []

    for index, item in enumerate(raw_evidence):
        if not isinstance(item, dict):
            raise EvidenceIngestionError(
                f"Evidence item at index {index} must be an object."
            )

        try:
            evidence_items.append(
                EvidenceItem.model_validate(item)
            )
        except Exception as exc:
            raise EvidenceIngestionError(
                f"Invalid evidence item at index {index}."
            ) from exc

    if not evidence_items:
        raise EvidenceIngestionError(
            "At least one evidence item is required."
        )

    return evidence_items