from app.schemas.case import TroubleshootingCase
from app.schemas.diagnosis import Diagnosis
from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding
from app.services.ai.prompt_builder import build_diagnosis_prompt
from app.services.ai.providers.base import LLMProvider
from app.services.ai.response_parser import parse_diagnosis_response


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
                + (f" = {item.value}" if item.value else "")
            )
            for item in evidence
        ]

        return Diagnosis(
            case_id=case.case_id,
            root_cause="Insufficient evidence",
            supporting_evidence=observed_evidence or [
                "No diagnostic evidence was provided."
            ],
            confidence=0.0,
            recommended_actions=[
                "Collect additional network evidence before determining the root cause."
            ],
            uncertainty=[
                "No deterministic troubleshooting rule matched the available evidence."
            ],
            requires_human_review=True,
        )

    strongest_finding = matched_findings[0]

    return Diagnosis(
        case_id=case.case_id,
        root_cause=strongest_finding.finding,
        supporting_evidence=strongest_finding.evidence,
        confidence=0.8,
        recommended_actions=[
            strongest_finding.recommended_action
            or "Investigate the condition identified by the deterministic rule."
        ],
        uncertainty=[
            "This preliminary diagnosis is based on deterministic evidence and requires validation."
        ],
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

    return parse_diagnosis_response(raw_response)