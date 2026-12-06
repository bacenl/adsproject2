"""Generate repeatable weighted graphs and solve small instances exactly."""

from itertools import product
from random import Random

from common import Graph


def generate(n: int, density: float, seed: int) -> Graph:
    """Include each possible edge with probability density, with weight 1–100."""
    graph = Graph(n)
    rng = Random(seed)
    for first in range(n):
        for second in range(first + 1, n):
            # Draw a weight even for omitted edges so density sweeps reuse weights.
            included = rng.random() < density
            weight = rng.randint(1, 100)
            if included:
                graph.add_edge(first, second, weight)
    return graph


def edges_of(graph: Graph) -> list[tuple[int, int, int]]:
    return [
        (first, second, weight)
        for first, neighbors in graph.adj.items()
        for second, weight in neighbors.items()
        if first < second
    ]


def cut_weight(edges: list[tuple[int, int, int]], partition: list[bool] | tuple[bool, ...]) -> int:
    return sum(weight for first, second, weight in edges if partition[first] != partition[second])


def exact_max_cut(n: int, edges: list[tuple[int, int, int]]) -> int:
    if n == 0:
        return 0
    # Fix vertex zero on one side. Reversing every side gives the same cut.
    return max(cut_weight(edges, (False, *rest)) for rest in product((False, True), repeat=n - 1))
