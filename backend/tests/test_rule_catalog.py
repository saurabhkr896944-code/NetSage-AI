from app.services.rule_catalog import get_rule_catalog


def test_rule_catalog_contains_ten_rules() -> None:
    catalog = get_rule_catalog()

    assert len(catalog) == 10

    rule_ids = [rule.rule_id for rule in catalog]

    assert rule_ids == [
        "RULE-001",
        "RULE-002",
        "RULE-003",
        "RULE-004",
        "RULE-005",
        "RULE-006",
        "RULE-007",
        "RULE-008",
        "RULE-009",
        "RULE-010",
    ]


def test_rule_catalog_contains_unique_rule_ids() -> None:
    catalog = get_rule_catalog()

    rule_ids = [rule.rule_id for rule in catalog]

    assert len(rule_ids) == len(set(rule_ids))


def test_rule_catalog_contains_rule_metadata() -> None:
    catalog = get_rule_catalog()

    for rule in catalog:
        assert rule.name
        assert rule.category
        assert rule.severity
        assert rule.rule_class