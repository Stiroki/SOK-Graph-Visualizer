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

def convert_value(raw_value:str, target_type:type):
    try:
        if target_type == int:
            if "." in raw_value:
                return float(raw_value)
            return int(raw_value)
        elif target_type == float:
            return float(raw_value)
        elif target_type == date:
            return date.fromisoformat(raw_value)
        else:
            return raw_value
    except ValueError:
        raise FilterError(
            "Vrednost '" + raw_value + "' nije odgovarajućeg tipa, " + "očekivan je tip " + target_type.__name__ + "."
        )

def compare(node_value, comparator:str, value) -> bool:
    if comparator == "==":
        return node_value == value
    elif comparator == "!=":
        return node_value != value
    elif comparator == ">":
        return node_value > value
    elif comparator == ">=":
        return node_value >= value
    elif comparator == "<":
        return node_value < value
    elif comparator == "<=":
        return node_value <= value
    return False

def filter_graph(graph: Graph, query: str) -> Graph:
    conditions = parse_filter(query)
    matching_ids=[]

    for node in graph.nodes.values():
        passed=True
        for attribute, comparator, raw_value in conditions:
            if attribute not in node.attributes:
                passed=False
                break
            node_value=node.attributes[attribute]
            value=convert_value(raw_value, type(node_value))
            if not compare(node_value, comparator, value):
                passed=False
                break
        if passed:
            matching_ids.append(node.id)
    return graph.create_subgraph(matching_ids)

def search_graph(graph: Graph, query: str) -> Graph:
    normalized_query = query.strip().lower()
    if normalized_query == "":
        return graph.create_subgraph(graph.nodes.keys())

    matching_ids = []
    for node in graph.nodes.values():
        for key, value in node.attributes.items():
            if normalized_query in key.lower() or normalized_query in str(value).lower():
                matching_ids.append(node.id)
                break

    return graph.create_subgraph(matching_ids)