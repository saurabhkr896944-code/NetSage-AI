from app.services.rule_catalog import get_rule_catalog


def test_rule_catalog_contains_thirty_three_rules() -> None:
    catalog = get_rule_catalog()

    assert len(catalog) == 33

    rule_ids = [
        definition.rule_id
        for definition in catalog
    ]

    assert rule_ids == [
        f"RULE-{number:03d}"
        for number in range(1, 34)
    ]


def test_rule_catalog_has_unique_rule_ids() -> None:
    catalog = get_rule_catalog()

    rule_ids = [
        definition.rule_id
        for definition in catalog
    ]

    assert len(rule_ids) == len(set(rule_ids))


def test_rule_catalog_definitions_are_complete() -> None:
    catalog = get_rule_catalog()

    for definition in catalog:
        assert definition.rule_id
        assert definition.name
        assert definition.category
        assert definition.severity
        assert definition.rule_class