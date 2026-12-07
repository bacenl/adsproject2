import unittest

from algorithms.epsilon_search import epsilon_search
from algorithms.greedy import greedy
from algorithms.kernighan_lin import kernighan_lin
from algorithms.local_search import local_search
from common import Graph


class MaxCutTests(unittest.TestCase):
    def test_epsilon_rejects_gain_equal_to_updated_threshold(self):
        graph = Graph(4)
        edges = [(0, 1, 10), (2, 3, 1)]
        for start, end, weight in edges:
            graph.add_edge(start, end, weight)
        initial_partition = [False, False, False, False]

        graph.reset_partition(initial_partition)
        basic_weight = local_search(graph)
        self.assertEqual(basic_weight, 11)
        self.assertEqual(basic_weight, sum(
            weight for start, end, weight in edges
            if graph.partition[start] != graph.partition[end]
        ))

        graph.reset_partition(initial_partition)
        epsilon_weight = epsilon_search(graph, 0.2)
        self.assertEqual(epsilon_weight, 10)
        self.assertEqual(graph.get_gain(2), 1)
        self.assertEqual(epsilon_weight, sum(
            weight for start, end, weight in edges
            if graph.partition[start] != graph.partition[end]
        ))

    def test_reset_and_reverse_flip_restore_the_cut(self):
        graph = Graph(3)
        partition = [True, False, False]
        graph.reset_partition(partition)
        graph.add_edge(0, 1, 5)
        graph.add_edge(1, 0, 7)
        graph.add_edge(1, 2, 2)
        self.assertEqual(graph.cut_weight, 7)

        graph.flip(1)
        self.assertEqual(graph.cut_weight, 2)
        graph.flip(1)
        self.assertEqual(graph.partition, partition)
        self.assertEqual(graph.cut_weight, 7)

        graph.flip(1)
        graph.reset_partition(partition)
        self.assertEqual(graph.cut_weight, 7)
        graph.reset_partition()
        self.assertEqual(graph.cut_weight, 0)

    def test_all_searches_handle_empty_graph(self):
        graph = Graph(0)
        self.assertEqual(local_search(graph), 0)
        self.assertEqual(epsilon_search(graph, 0.2), 0)
        self.assertEqual(kernighan_lin(graph), 0)

    def test_kernighan_lin_keeps_improving_prefix_after_a_downhill_move(self):
        graph = Graph(4)
        edges = [(0, 3, 3), (1, 2, 3), (2, 3, 2)]
        for start, end, weight in edges:
            graph.add_edge(start, end, weight)
        graph.reset_partition([True, True, False, False])

        self.assertEqual(local_search(graph), 6)
        self.assertTrue(all(graph.get_gain(vertex) < 0 for vertex in range(graph.size)))
        self.assertEqual(kernighan_lin(graph), 8)
        self.assertTrue(all(graph.partition[start] != graph.partition[end] for start, end, _ in edges))

        best_partition = graph.partition[:]
        self.assertEqual(kernighan_lin(graph), 8)
        self.assertEqual(graph.partition, best_partition)

    def test_both_searches_take_the_first_improvement(self):
        graph = Graph(3)
        graph.add_edge(0, 1, 1)
        graph.add_edge(1, 2, 4)
        graph.add_edge(0, 2, 1)

        self.assertEqual(local_search(graph), 5)
        self.assertEqual(graph.partition, [True, True, False])

        graph.reset_partition()
        self.assertEqual(epsilon_search(graph, 0.2), 5)
        self.assertEqual(graph.partition, [True, True, False])

    def test_greedy_places_each_vertex_opposite_its_heavier_side(self):
        graph = Graph(3)
        graph.add_edge(0, 1, 1)
        graph.add_edge(1, 2, 4)
        graph.add_edge(0, 2, 1)
        graph.reset_partition([True, True, True])  # greedy must ignore this start

        self.assertEqual(greedy(graph), 5)
        self.assertEqual(graph.partition, [False, True, False])
        self.assertEqual(graph.cut_weight, 5)

    def test_greedy_handles_empty_and_edgeless_graphs(self):
        self.assertEqual(greedy(Graph(0)), 0)
        self.assertEqual(greedy(Graph(3)), 0)

    def test_greedy_cuts_at_least_half_of_the_total_weight(self):
        from random import Random
        for seed in range(50):
            rng = Random(seed)
            n = rng.randint(2, 12)
            graph = Graph(n)
            total = 0
            for first in range(n):
                for second in range(first + 1, n):
                    if rng.random() < 0.5:
                        weight = rng.randint(1, 20)
                        graph.add_edge(first, second, weight)
                        total += weight
            self.assertGreaterEqual(2 * greedy(graph), total)

