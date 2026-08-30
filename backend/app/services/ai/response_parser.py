import json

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

    try:
        return Diagnosis.model_validate(payload)
    except ValidationError as exc:
        raise DiagnosisParseError(
            "LLM response does not match the Diagnosis schema."
        ) from exc