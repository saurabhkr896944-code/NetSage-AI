from app.schemas.case import TroubleshootingCase
from app.schemas.diagnosis import Diagnosis
from app.schemas.evidence import EvidenceItem
from app.services.ai.diagnosis import (
    create_diagnosis,
    create_llm_diagnosis,
)
from app.services.ai.providers.base import LLMProvider
from app.services.ai.providers.openai_provider import (
    LLMProviderError,
)
from app.services.case_analyzer import analyze_case


def diagnose_case(
    provider: LLMProvider,
    case: TroubleshootingCase,
    evidence: list[EvidenceItem],
) -> Diagnosis:
    findings = analyze_case(
        case,
        evidence,
    )

    try:
        return create_llm_diagnosis(
            provider,
            case,
            evidence,
            findings,
        )
    except LLMProviderError:
        return create_diagnosis(
            case,
            evidence,
            findings,
        )