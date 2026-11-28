import unittest
from datetime import date

from sok_api.model import Edge, Graph, Node
from sok_platform.query import FilterError, filter_graph, parse_filter

def make_graph() -> Graph:
    g = Graph(directed=True)
    ana = Node("1", {"Name": "Ana", "Age": 25, "Height": 160.5, "Born": date(2000, 3, 10)})
    marko = Node("2", {"Name": "Marko", "Age": 30, "Height": 175.0, "Born": date(1995, 7, 1)})
    nikola = Node("3", {"Name": "Nikola", "Age": 40, "Height": 182.3, "Born": date(1985, 1, 20)})
    jelena = Node("4", {"Name": "Jelena", "Age": 15})
    for n in (ana, marko, nikola, jelena):
        g.add_node(n)

    g.add_edge(Edge("e12", ana, marko))
    g.add_edge(Edge("e23", marko, nikola))
    g.add_edge(Edge("e31", nikola, ana))
    g.add_edge(Edge("e34", nikola, jelena))
    return g

class TestFilterGraph(unittest.TestCase):
    def setUp(self):
        self.graph = make_graph()

    def test_all_comparators_int(self):
        self.assertEqual(set(filter_graph(self.graph, "Age == 30").nodes), {"2"})
        self.assertEqual(set(filter_graph(self.graph, "Age != 30").nodes), {"1", "3", "4"})
        self.assertEqual(set(filter_graph(self.graph, "Age > 25").nodes), {"2", "3"})
        self.assertEqual(set(filter_graph(self.graph, "Age >= 25").nodes), {"1", "2", "3"})
        self.assertEqual(set(filter_graph(self.graph, "Age < 25").nodes), {"4"})
        self.assertEqual(set(filter_graph(self.graph, "Age <= 25").nodes), {"1", "4"})

    def test_int_compared_as_number_not_string(self):
        result = filter_graph(self.graph, "Age < 100")
        self.assertEqual(len(result.nodes), 4)

    def test_string_attribute(self):
        result = filter_graph(self.graph, "Name == Marko")
        self.assertEqual(set(result.nodes), {"2"})

    def test_float_attribute(self):
        result = filter_graph(self.graph, "Height > 170")
        self.assertEqual(set(result.nodes), {"2", "3"})

    def test_date_attribute(self):
        result = filter_graph(self.graph, "Born < 1996-01-01")
        self.assertEqual(set(result.nodes), {"2", "3"})

    def test_nodes_without_attribute_are_skipped(self):
        result = filter_graph(self.graph, "Height > 0")
        self.assertNotIn("4", result.nodes)

    def test_unknown_attribute_gives_empty_graph(self):
        result = filter_graph(self.graph, "Salary > 1000")
        self.assertEqual(len(result.nodes), 0)
        self.assertEqual(len(result.edges), 0)

    def test_wrong_value_type_raises_error(self):
        with self.assertRaises(FilterError):
            filter_graph(self.graph, "Age > abc")
        with self.assertRaises(FilterError):
            filter_graph(self.graph, "Born > nije_datum")

    def test_multiple_conditions(self):
        result = filter_graph(self.graph, "Age > 20 && Height < 180")
        self.assertEqual(set(result.nodes), {"1", "2"})

    def test_subgraph_keeps_only_edges_between_matching_nodes(self):
        result = filter_graph(self.graph, "Age >= 25")
        self.assertEqual(set(result.edges), {"e12", "e23", "e31"})

    def test_successive_filters(self):
        g2 = filter_graph(self.graph, "Age > 20")
        g3 = filter_graph(g2, "Height < 180")
        self.assertEqual(set(g2.nodes), {"1", "2", "3"})
        self.assertEqual(set(g3.nodes), {"1", "2"})
        self.assertEqual(set(g3.edges), {"e12"})

    def test_original_graph_not_changed(self):
        filter_graph(self.graph, "Age > 30")
        self.assertEqual(len(self.graph.nodes), 4)
        self.assertEqual(len(self.graph.edges), 4)

    def test_undirected_graph(self):
        g = Graph(directed=False)
        a = Node("A", {"x": 1})
        b = Node("B", {"x": 2})
        g.add_node(a)
        g.add_node(b)
        g.add_edge(Edge("e1", a, b, directed=False))

        result = filter_graph(g, "x >= 1")
        self.assertFalse(result.directed)
        self.assertEqual(set(result.edges), {"e1"})


class TestParseFilter(unittest.TestCase):
    def test_parse_simple(self):
        self.assertEqual(parse_filter("Age > 30"), [("Age", ">", "30")])

    def test_parse_without_spaces(self):
        self.assertEqual(parse_filter("Age>=30"), [("Age", ">=", "30")])
        self.assertEqual(parse_filter("Age!=30"), [("Age", "!=", "30")])

    def test_parse_quoted_value(self):
        self.assertEqual(parse_filter("Name == 'Tom'"), [("Name", "==", "Tom")])

    def test_parse_multiple_conditions(self):
        self.assertEqual(
            parse_filter("Age>30 && Height>=150"),[("Age", ">", "30"), ("Height", ">=", "150")],)

    def test_parse_invalid_query(self):
        with self.assertRaises(FilterError):
            parse_filter("")
        with self.assertRaises(FilterError):
            parse_filter("Age 30")
        with self.assertRaises(FilterError):
            parse_filter("Age =< 30")
        with self.assertRaises(FilterError):
            parse_filter("> 30")

if __name__ == '__main__':
    unittest.main()