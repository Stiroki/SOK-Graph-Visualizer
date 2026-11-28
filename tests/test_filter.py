import unittest
from datetime import date

from sok_api.model import Edge, Graph, Node
from sok_platform.query import FilterError, filter_graph, parse_filter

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