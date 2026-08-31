import json
import re

from pydantic import ValidationError

from app.schemas.diagnosis import Diagnosis


class DiagnosisParseError(ValueError):
    """Raised when an LLM response cannot be converted into a Diagnosis."""


def parse_diagnosis_response(response: str) -> Diagnosis:
    if not response or not response.strip():
        raise DiagnosisParseError(
            "LLM returned an empty response."
        )

    try:
        payload = json.loads(response)
    except json.JSONDecodeError as exc:
        raise DiagnosisParseError(
            "LLM response is not valid JSON."
        ) from exc

    if not isinstance(payload, dict):
        raise DiagnosisParseError(
            "LLM response must be a JSON object."
        )

    try:
        return Diagnosis.model_validate(payload)
    except ValidationError as exc:
        raise DiagnosisParseError(
            "LLM response does not match the Diagnosis schema."
        ) from exc


def _normalize_text(value: str) -> str:
    """Normalize text for conservative evidence comparison."""
    value = value.strip().lower()

    value = re.sub(
        r"[^a-z0-9.%/_-]+",
        " ",
        value,
    )

    value = re.sub(
        r"\s+",
        " ",
        value,
    )

    return value.strip()


def _evidence_is_traceable(
    support: str,
    sources: list[str],
) -> bool:
    """
    Determine whether a supporting-evidence statement can be traced
    to one of the supplied evidence or deterministic findings.

    The comparison allows formatting differences such as:

        Interface utilization: 96%

    versus:

        Interface: Interface utilization = 96%

    while still requiring meaningful textual overlap.
    """

    support_normalized = _normalize_text(support)

    if not support_normalized:
        return False

    for source in sources:
        source_normalized = _normalize_text(source)

        if not source_normalized:
            continue

        if (
            source_normalized in support_normalized
            or support_normalized in source_normalized
        ):
            return True

        support_tokens = set(
            support_normalized.split()
        )
        source_tokens = set(
            source_normalized.split()
        )

        meaningful_support_tokens = {
            token
            for token in support_tokens
            if len(token) >= 3
        }

        meaningful_source_tokens = {
            token
            for token in source_tokens
            if len(token) >= 3
        }

        if not meaningful_support_tokens:
            continue

        overlap = (
            meaningful_support_tokens
            & meaningful_source_tokens
        )

        if len(overlap) >= min(
            2,
            len(meaningful_support_tokens),
        ):
            return True

    return False


def validate_diagnosis_grounding(
    diagnosis: Diagnosis,
    evidence: list[str],
    rule_findings: list[str],
) -> Diagnosis:
    """
    Validate that the diagnosis is grounded in supplied evidence
    and deterministic rule findings.

    The validator intentionally uses conservative checks. It does not
    attempt to determine whether the diagnosis is technically correct;
    it checks whether the response contains traceable supporting material.
    """

    available_evidence = [
        item.strip()
        for item in evidence
        if item and item.strip()
    ]

    available_findings = [
        item.strip()
        for item in rule_findings
        if item and item.strip()
    ]

    supporting_evidence = [
        item.strip()
        for item in diagnosis.supporting_evidence
        if item and item.strip()
    ]

    if not supporting_evidence:
        raise DiagnosisParseError(
            "Diagnosis must contain supporting evidence."
        )

    combined_sources = (
        available_evidence
        + available_findings
    )

    if not combined_sources:
        raise DiagnosisParseError(
            "Diagnosis cannot claim a grounded conclusion "
            "without supplied evidence or rule findings."
        )

    grounded_items = sum(
        _evidence_is_traceable(
            support,
            combined_sources,
        )
        for support in supporting_evidence
    )

    if grounded_items == 0:
        raise DiagnosisParseError(
            "Diagnosis supporting evidence is not traceable "
            "to the supplied evidence or rule findings."
        )

    return diagnosis