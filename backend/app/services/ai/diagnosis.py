from app.schemas.case import TroubleshootingCase
from app.schemas.diagnosis import Diagnosis
from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding

from app.services.ai.prompt_builder import build_diagnosis_prompt
from app.services.ai.providers.base import LLMProvider
from app.services.ai.response_parser import (
    parse_diagnosis_response,
    validate_diagnosis_grounding,
)


def build_diagnosis_context(
    case: TroubleshootingCase,
    evidence: list[EvidenceItem],
    findings: list[RuleFinding],
) -> dict:
    return {
        "case": case.model_dump(),
        "evidence": [
            item.model_dump(mode="json")
            for item in evidence
        ],
        "rule_findings": [
            finding.model_dump()
            for finding in findings
        ],
    }


def create_diagnosis(
    case: TroubleshootingCase,
    evidence: list[EvidenceItem],
    findings: list[RuleFinding],
) -> Diagnosis:
    matched_findings = [
        finding
        for finding in findings
        if finding.matched
    ]

    if not matched_findings:
        observed_evidence = [
            (
                f"{item.category}: "
                f"{item.observation}"
                + (
                    f" = {item.value}"
                    if item.value
                    else ""
                )
            )
            for item in evidence
        ]

        return Diagnosis(
            case_id=case.case_id,
            root_cause="Insufficient evidence",
            supporting_evidence=(
                observed_evidence
                or [
                    "No diagnostic evidence was provided."
                ]
            ),
            confidence=0.0,
            recommended_actions=[
                "Collect additional network evidence before "
                "determining the root cause."
            ],
            uncertainty=[
                "No deterministic troubleshooting rule matched "
                "the available evidence."
            ],
            requires_human_review=True,
        )

    strongest_finding = max(
        matched_findings,
        key=lambda finding: _severity_weight(
            finding.severity
        ),
    )

    matched_count = len(matched_findings)

    confidence = _calculate_fallback_confidence(
        strongest_finding.severity,
        matched_count,
    )

    uncertainty = [
        "This preliminary diagnosis is based on deterministic "
        "evidence and requires validation."
    ]

    if matched_count > 1:
        uncertainty.append(
            f"{matched_count} deterministic rules matched the "
            "available evidence; additional investigation may "
            "be required to distinguish contributing causes."
        )

    return Diagnosis(
        case_id=case.case_id,
        root_cause=strongest_finding.finding,
        supporting_evidence=strongest_finding.evidence,
        confidence=confidence,
        recommended_actions=[
            strongest_finding.recommended_action
            or (
                "Investigate the condition identified by "
                "the deterministic rule."
            )
        ],
        uncertainty=uncertainty,
        requires_human_review=True,
    )


def create_llm_diagnosis(
    provider: LLMProvider,
    case: TroubleshootingCase,
    evidence: list[EvidenceItem],
    findings: list[RuleFinding],
) -> Diagnosis:
    prompt = build_diagnosis_prompt(
        case,
        evidence,
        findings,
    )

    raw_response = provider.generate(prompt)

    diagnosis = parse_diagnosis_response(
        raw_response
    )

    evidence_text = [
        (
            f"{item.category}: "
            f"{item.observation}"
            + (
                f" = {item.value}"
                if item.value
                else ""
            )
        )
        for item in evidence
    ]

    finding_text: list[str] = []

    for finding in findings:
        finding_text.append(
            finding.finding
        )

        finding_text.extend(
            finding.evidence
        )

    return validate_diagnosis_grounding(
        diagnosis,
        evidence_text,
        finding_text,
    )


def _severity_weight(
    severity: str,
) -> int:
    weights = {
        "critical": 4,
        "high": 3,
        "medium": 2,
        "low": 1,
        "info": 0,
    }

    return weights.get(
        severity.lower(),
        0,
    )


def _calculate_fallback_confidence(
    severity: str,
    matched_count: int,
) -> float:
    """
    Produce a conservative confidence score for deterministic
    fallback diagnoses.
    """

    baseline = {
        "critical": 0.90,
        "high": 0.80,
        "medium": 0.75,
        "low": 0.65,
        "info": 0.50,
    }.get(
        severity.lower(),
        0.60,
    )

    if matched_count >= 2:
        baseline += 0.05

    return min(
        round(baseline, 2),
        0.95,
    )