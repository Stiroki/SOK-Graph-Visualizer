import unittest
from typing import List, Dict, Any

from sok_api import DataSourcePlugin, VisualizerPlugin, Graph, Node, Edge
from sok_platform.core import PlatformService

class StubDataSource(DataSourcePlugin):
    def name(self) -> str:
        return "Stub Data Source"

    def identifier(self) -> str:
        return "stub_data_source"

    def get_required_parameters(self) -> List[str]:
        return []

    def load(self, params: Dict[str, Any]) -> Graph:
        g = Graph()
        g.add_node(Node("1"))
        g.add_node(Node("2"))
        g.add_node(Node("3"))
        g.add_edge(Edge("e1", g.nodes["1"], g.nodes["2"]))
        g.add_edge(Edge("e2", g.nodes["2"], g.nodes["3"]))
        return g

class StubVisualizer(VisualizerPlugin):
    def __init__(self):
        self.last_graph = None

    def name(self) -> str:
        return "Stub Visualizer"

    def identifier(self) -> str:
        return "stub_visualizer"

    def render(self, graph: Graph) -> str:
        html = f"<div>nodes={len(graph.nodes)} edges={len(graph.edges)}</div>"
        self.last_graph=graph
        return html

class TestPluginCommunication(unittest.TestCase):
        def setUp(self):
            self.service = PlatformService()
            self.data_source = StubDataSource()
            self.visualizer= StubVisualizer()
            self.service.data_sources.append(self.data_source)
            self.service.visualizers.append(self.visualizer)

        def test_load_graph_from_data_source(self):
            graph = self.service.load_graph("stub_data_source", {})

            self.assertEqual(len(graph.nodes), 3)
            self.assertEqual(len(graph.edges), 2)
            self.assertIs(self.service.current_graph, graph)

        def test_render_current_graph(self):
            graph = self.service.load_graph("stub_data_source", {})
            html = self.service.render_graph("stub_visualizer")

            self.assertEqual(html, "<div>nodes=3 edges=2</div>")
            self.assertIs(self.visualizer.last_graph, graph)

        def test_render_subgraph(self):
            graph = self.service.load_graph("stub_data_source", {})
            sub = graph.create_subgraph(["1", "2"])
            html = self.service.render_graph("stub_visualizer", graph=sub)

            self.assertEqual(html, "<div>nodes=2 edges=1</div>")
            self.assertIs(self.visualizer.last_graph, sub)

        def test_unknown_plugin_raises(self):
            with self.assertRaises(ValueError):
                self.service.load_graph("nepoznato", {})

            with self.assertRaises(ValueError):
                self.service.render_graph("nepoznato")

        def test_render_without_graph_raises(self):
            with self.assertRaises(ValueError):
                self.service.render_graph("stub_visualizer")

if __name__ == "__main__":
    unittest.main()