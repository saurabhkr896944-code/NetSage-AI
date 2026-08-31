import csv
from pathlib import Path

from app.schemas.case import TroubleshootingCase


REQUIRED_COLUMNS = {
    "case_id",
    "title",
    "device_type",
    "symptoms",
    "evidence",
    "rule_ids",
    "expected_root_cause",
    "expected_action",
}


def load_cases(
    csv_path: str | Path,
) -> list[TroubleshootingCase]:
    path = Path(csv_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Case dataset not found: {path}"
        )

    with path.open(
        mode="r",
        encoding="utf-8-sig",
        newline="",
    ) as file:
        reader = csv.DictReader(file)

        if reader.fieldnames is None:
            raise ValueError(
                "Case dataset has no header row."
            )

        reader.fieldnames = [
            field.strip().lstrip("\ufeff")
            for field in reader.fieldnames
            if field is not None
        ]

        missing_columns = (
            REQUIRED_COLUMNS - set(reader.fieldnames)
        )

        if missing_columns:
            raise ValueError(
                "Case dataset is missing columns: "
                f"{sorted(missing_columns)}"
            )

        cases: list[TroubleshootingCase] = []

        for row in reader:
            normalized_row = {
                key.strip().lstrip("\ufeff"): (
                    value.strip()
                    if isinstance(value, str)
                    else value
                )
                for key, value in row.items()
                if key is not None
            }

            symptoms = [
                symptom.strip()
                for symptom in normalized_row["symptoms"].split(";")
                if symptom.strip()
            ]

            evidence_text = normalized_row["evidence"].strip()

            evidence: dict[str, str] = {}

            if evidence_text:
                key, separator, value = evidence_text.partition(":")

                if separator:
                    evidence[key.strip()] = value.strip()
                else:
                    evidence["observation"] = evidence_text

            rule_ids = [
                rule_id.strip()
                for rule_id in normalized_row["rule_ids"].split(";")
                if rule_id.strip()
            ]

            cases.append(
                TroubleshootingCase(
                    case_id=normalized_row["case_id"],
                    title=normalized_row["title"],
                    device_type=normalized_row["device_type"],
                    symptoms=symptoms,
                    evidence=evidence,
                    topology_note=(
                        normalized_row.get("topology_note")
                        or None
                    ),
                    show_output=(
                        normalized_row.get("show_output")
                        or None
                    ),
                    rule_ids=rule_ids,
                    expected_root_cause=(
                        normalized_row["expected_root_cause"]
                        or None
                    ),
                    expected_action=(
                        normalized_row["expected_action"]
                        or None
                    ),
                    osi_layer=(
                        normalized_row.get("osi_layer")
                        or None
                    ),
                    concept=(
                        normalized_row.get("concept")
                        or None
                    ),
                    severity=(
                        normalized_row.get("severity")
                        or None
                    ),
                )
            )

    return cases