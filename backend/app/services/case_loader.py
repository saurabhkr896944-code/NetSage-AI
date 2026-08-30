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


def load_cases(csv_path: str | Path) -> list[TroubleshootingCase]:
    path = Path(csv_path)

    if not path.exists():
        raise FileNotFoundError(f"Case dataset not found: {path}")

    with path.open(
        mode="r",
        encoding="utf-8",
        newline="",
    ) as file:
        reader = csv.DictReader(file)

        if reader.fieldnames is None:
            raise ValueError("Case dataset has no header row.")

        missing_columns = REQUIRED_COLUMNS - set(reader.fieldnames)

        if missing_columns:
            raise ValueError(
                f"Case dataset is missing columns: "
                f"{sorted(missing_columns)}"
            )

        cases: list[TroubleshootingCase] = []

        for row in reader:
            symptoms = [
                symptom.strip()
                for symptom in row["symptoms"].split(";")
                if symptom.strip()
            ]

            evidence_text = row["evidence"].strip()

            evidence: dict[str, str] = {}

            if evidence_text:
                key, separator, value = evidence_text.partition(":")

                if separator:
                    evidence[key.strip()] = value.strip()
                else:
                    evidence["observation"] = evidence_text

            rule_ids = [
                rule_id.strip()
                for rule_id in row["rule_ids"].split(";")
                if rule_id.strip()
            ]

            cases.append(
                TroubleshootingCase(
                    case_id=row["case_id"].strip(),
                    title=row["title"].strip(),
                    device_type=row["device_type"].strip(),
                    symptoms=symptoms,
                    evidence=evidence,
                    rule_ids=rule_ids,
                    expected_root_cause=(
                        row["expected_root_cause"].strip()
                        or None
                    ),
                    expected_action=(
                        row["expected_action"].strip()
                        or None
                    ),
                )
            )

    return cases