from pathlib import Path

from app.services.case_loader import load_cases


CASE_DATASET = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "cases"
    / "cases.csv"
)


def test_case_dataset_loads() -> None:
    cases = load_cases(CASE_DATASET)

    assert len(cases) == 10


def test_case_ids_are_unique() -> None:
    cases = load_cases(CASE_DATASET)

    case_ids = [case.case_id for case in cases]

    assert len(case_ids) == len(set(case_ids))


def test_case_dataset_contains_required_information() -> None:
    cases = load_cases(CASE_DATASET)

    for case in cases:
        assert case.case_id
        assert case.title
        assert case.device_type
        assert case.symptoms
        assert case.evidence
        assert case.expected_root_cause
        assert case.expected_action