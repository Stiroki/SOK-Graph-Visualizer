import unittest
from datetime import date

from sok_api.model import Edge, Graph, Node
from sok_platform.query import filter_graph, search_graph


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


class TestSearchGraph(unittest.TestCase):
    def setUp(self):
        self.graph = make_graph()

    def test_search_by_partial_value(self):
        result = search_graph(self.graph, "ko")
        self.assertEqual(set(result.nodes), {"2", "3"})
        self.assertEqual(set(result.edges), {"e23"})

    def test_search_case_insensitive_value(self):
        result = search_graph(self.graph, "MARKO")
        self.assertEqual(set(result.nodes), {"2"})

    def test_search_by_attribute_name(self):
        result = search_graph(self.graph, "heigh")
        self.assertEqual(set(result.nodes), {"1", "2", "3"})
        self.assertEqual(set(result.edges), {"e12", "e23", "e31"})

    def test_search_int_value(self):
        result = search_graph(self.graph, "25")
        self.assertEqual(set(result.nodes), {"1"})

    def test_search_float_value(self):
        result = search_graph(self.graph, "182.3")
        self.assertEqual(set(result.nodes), {"3"})

    def test_search_date_value(self):
        result = search_graph(self.graph, "1995-07")
        self.assertEqual(set(result.nodes), {"2"})

    def test_empty_or_whitespace_query_returns_full_copy(self):
        for q in ("", "   "):
            result = search_graph(self.graph, q)
            self.assertEqual(set(result.nodes), {"1", "2", "3", "4"})
            self.assertEqual(set(result.edges), {"e12", "e23", "e31", "e34"})

    def test_no_matches_returns_empty_graph(self):
        result = search_graph(self.graph, "nepostoji")
        self.assertEqual(len(result.nodes), 0)
        self.assertEqual(len(result.edges), 0)

    def test_node_without_attributes_is_skipped(self):
        self.graph.add_node(Node("5"))
        result = search_graph(self.graph, "Ana")
        self.assertEqual(set(result.nodes), {"1"})

    def test_successive_search_and_filter(self):
        g2 = filter_graph(self.graph, "Age >= 25")
        g3 = search_graph(g2, "ko")
        g4 = filter_graph(g3, "Age > 35")

        self.assertEqual(set(g2.nodes), {"1", "2", "3"})
        self.assertEqual(set(g3.nodes), {"2", "3"})
        self.assertEqual(set(g3.edges), {"e23"})
        self.assertEqual(set(g4.nodes), {"3"})
        self.assertEqual(len(g4.edges), 0)

    def test_successive_searches(self):
        g2 = search_graph(self.graph, "Height")
        g3 = search_graph(g2, "ana")
        self.assertEqual(set(g2.nodes), {"1", "2", "3"})
        self.assertEqual(set(g3.nodes), {"1"})

    def test_original_graph_not_changed(self):
        result = search_graph(self.graph, "Marko")
        result.nodes["2"].set_attribute("Age", 99)
        self.assertEqual(len(self.graph.nodes), 4)
        self.assertEqual(len(self.graph.edges), 4)
        self.assertEqual(self.graph.nodes["2"].get_attribute("Age"), 30)

    def test_undirected_graph(self):
        g = Graph(directed=False)
        a = Node("A", {"role": "admin"})
        b = Node("B", {"role": "superadmin"})
        c = Node("C", {"role": "guest"})
        for n in (a, b, c):
            g.add_node(n)
        g.add_edge(Edge("e1", a, b, directed=False))
        g.add_edge(Edge("e2", b, c, directed=False))

        result = search_graph(g, "admin")
        self.assertFalse(result.directed)
        self.assertEqual(set(result.nodes), {"A", "B"})
        self.assertEqual(set(result.edges), {"e1"})


if __name__ == "__main__":
    unittest.main()