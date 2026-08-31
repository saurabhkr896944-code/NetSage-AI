from pathlib import Path

from app.services.case_loader import load_cases
from app.services.rule_catalog import get_rule_catalog


CASE_DATASET = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "cases"
    / "cases.csv"
)


EXPECTED_CASE_COUNT = 33


def test_case_dataset_loads() -> None:
    cases = load_cases(CASE_DATASET)

    assert len(cases) == EXPECTED_CASE_COUNT


def test_case_ids_are_unique() -> None:
    cases = load_cases(CASE_DATASET)

    case_ids = [
        case.case_id
        for case in cases
    ]

    assert len(case_ids) == len(set(case_ids))


def test_case_ids_are_sequential() -> None:
    cases = load_cases(CASE_DATASET)

    case_ids = [
        case.case_id
        for case in cases
    ]

    expected_ids = [
        f"CASE-{number:03d}"
        for number in range(1, EXPECTED_CASE_COUNT + 1)
    ]

    assert case_ids == expected_ids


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


def test_all_cases_have_rule_mappings() -> None:
    cases = load_cases(CASE_DATASET)

    assert len(cases) == EXPECTED_CASE_COUNT

    for case in cases:
        assert case.rule_ids, (
            f"{case.case_id} has no rule mapping"
        )


def test_case_rule_mappings_reference_existing_rules() -> None:
    cases = load_cases(CASE_DATASET)

    catalog = get_rule_catalog()

    valid_rule_ids = {
        rule.rule_id
        for rule in catalog
    }

    for case in cases:
        for rule_id in case.rule_ids:
            assert rule_id in valid_rule_ids, (
                f"{case.case_id} references unknown rule "
                f"{rule_id}"
            )


def test_each_case_has_exactly_one_rule_mapping() -> None:
    cases = load_cases(CASE_DATASET)

    for case in cases:
        assert len(case.rule_ids) == 1, (
            f"{case.case_id} should have exactly one "
            f"deterministic rule mapping"
        )