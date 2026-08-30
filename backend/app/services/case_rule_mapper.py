from app.schemas.case import TroubleshootingCase
from app.services.rule_catalog import get_rule_catalog


def get_rules_for_case(
    case: TroubleshootingCase,
):
    catalog = get_rule_catalog()

    rules_by_id = {
        definition.rule_id: definition.rule_class
        for definition in catalog
    }

    return [
        rules_by_id[rule_id]()
        for rule_id in case.rule_ids
        if rule_id in rules_by_id
    ]