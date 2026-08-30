from pathlib import Path

from app.services.case_loader import load_cases
from app.services.rule_catalog import get_rule_catalog


CASE_DATASET = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "cases"
    / "cases.csv"
)


def test_case_dataset_loads() -> None:
    cases = load_cases(CASE_DATASET)

    assert len(cases) >= 30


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


def test_initial_cases_have_rule_mappings() -> None:
    cases = load_cases(CASE_DATASET)

    initial_cases = [
        case
        for case in cases
        if case.case_id <= "CASE-010"
    ]

    assert len(initial_cases) == 10

    for case in initial_cases:
        assert case.rule_ids


def test_unimplemented_cases_can_have_empty_rule_mappings() -> None:
    cases = load_cases(CASE_DATASET)

    future_cases = [
        case
        for case in cases
        if case.case_id > "CASE-010"
    ]

    assert len(future_cases) >= 20


def test_case_rule_mappings_reference_existing_rules() -> None:
    cases = load_cases(CASE_DATASET)

    catalog = get_rule_catalog()
    valid_rule_ids = {rule.rule_id for rule in catalog}

    for case in cases:
        for rule_id in case.rule_ids:
            assert rule_id in valid_rule_ids