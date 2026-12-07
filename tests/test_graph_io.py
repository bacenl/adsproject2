import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "report"))

from algorithms.kernighan_lin import kernighan_lin
from algorithms.local_search import local_search
from generators import generate
from graph_io import graph_path, read_graph, write_graph


class GraphIoTests(unittest.TestCase):
    def test_round_trip_keeps_edges_order_and_search_results(self):
        with tempfile.TemporaryDirectory() as folder:
            for n, density, seed in ((30, 0.2, 0), (12, 0.5, 3), (10, 0.0, 1)):
                original = generate(n, density, seed)
                path = graph_path(folder, "E1", n, density, seed)
                write_graph(original, path)
                loaded = read_graph(path)

                self.assertEqual(loaded.size, original.size)
                self.assertEqual(dict(loaded.adj), dict(original.adj))
                self.assertEqual(list(loaded.adj), list(original.adj))
                for search in (local_search, kernighan_lin):
                    start = [bool(vertex % 2) for vertex in range(n)]
                    original.reset_partition(start)
                    loaded.reset_partition(start)
                    self.assertEqual(search(loaded), search(original))
                    self.assertEqual(loaded.partition, original.partition)

    def test_read_rejects_a_truncated_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.txt"
            path.write_text("3 2\n0 1 5\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                read_graph(path)


if __name__ == "__main__":
    unittest.main()
