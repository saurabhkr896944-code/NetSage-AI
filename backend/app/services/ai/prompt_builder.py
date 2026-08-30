import json
from pathlib import Path

from app.schemas.case import TroubleshootingCase
from app.schemas.evidence import EvidenceItem
from app.schemas.rule import RuleFinding


PROMPT_PATH = (
    Path(__file__).resolve().parents[3]
    / "prompts"
    / "diagnosis_system.txt"
)


def load_system_prompt() -> str:
    if not PROMPT_PATH.exists():
        raise FileNotFoundError(
            f"Diagnosis system prompt not found: {PROMPT_PATH}"
        )

    return PROMPT_PATH.read_text(encoding="utf-8")


def build_diagnosis_prompt(
    case: TroubleshootingCase,
    evidence: list[EvidenceItem],
    findings: list[RuleFinding],
) -> str:
    payload = {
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

    return (
        f"{load_system_prompt()}\n\n"
        "Analyze the following troubleshooting case.\n\n"
        "INPUT DATA:\n"
        f"{json.dumps(payload, indent=2)}\n\n"
        "Return only the structured diagnosis requested by the system instructions."
    )