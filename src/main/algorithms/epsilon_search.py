from math import isfinite

from common import Graph


def epsilon_search(graph: Graph, epsilon: float) -> int:
    """Flip the first vertex whose gain strictly exceeds the current threshold."""
    if not isfinite(epsilon) or epsilon < 0:
        raise ValueError("epsilon must be finite and nonnegative")
    if epsilon > 0 and graph.cut_weight < 0:
        raise ValueError("epsilon search requires a nonnegative starting cut")
    if graph.size == 0:
        return graph.cut_weight

    while True:
        threshold = 0
        if graph.cut_weight > 0:
            threshold = 2 * epsilon * graph.cut_weight / graph.size
        for node in graph.adj:
            if graph.get_gain(node) > threshold:
                graph.flip(node)
                break
        else:
            return graph.cut_weight
