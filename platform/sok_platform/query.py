from datetime import date
from typing import List, Tuple

from sok_api.model import Graph

COMPARATORS = [">=", "<=", ">", "<", "==", "!="]


class FilterError(Exception):
    def __init__(self, message: str):
        super().__init__(message)


def parse_condition(text: str) -> Tuple[str, str, str]:
    for comparator in COMPARATORS:
        if comparator in text:
            attribute, value = text.split(comparator, 1)
            attribute = attribute.strip()
            value = value.strip()

            if attribute == "" or value == "" or " " in attribute or "=" in attribute or "!" in attribute:
                break

            if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
                value = value[1:-1]

            return attribute, comparator, value

    raise FilterError(
        "Neispravan filter '" + text.strip() + "'." + " Ocekivani format je <naziv_atributa> <komparator> <vrednost_atributa>"
    )


def parse_filter(query: str) -> List[Tuple[str, str, str]]:
    if query.strip() == "":
        raise FilterError("Filter upit ne sme biti prazan")

    conditions = []

    for part in query.split("&&"):
        conditions.append(parse_condition(part))
    return conditions