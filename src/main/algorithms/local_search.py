from common import Graph


def local_search(graph: Graph) -> int:
    """Flip the first vertex with positive gain until no such vertex remains."""
    while True:
        for node in graph.adj:
            if graph.get_gain(node) > 0:
                graph.flip(node)
                break
        else:
            return graph.cut_weight
