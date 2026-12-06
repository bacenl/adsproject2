from common import Graph


def kernighan_lin(graph: Graph) -> int:
    """Improve an unrestricted cut using Kernighan–Lin passes of vertex flips.

    Each pass tries the best remaining flip even if it makes the cut worse.
    A vertex can move only once per pass. Keep the best improving initial
    sequence of moves and undo the rest.
    """
    vertices = tuple(sorted(graph.adj))
    while True:
        gains = {vertex: graph.get_gain(vertex) for vertex in vertices}
        moves = []
        best_prefix = 0
        best_weight = graph.cut_weight

        while gains:
            vertex = max(gains, key=gains.__getitem__)
            del gains[vertex]
            graph.flip(vertex)
            moves.append(vertex)

            if graph.cut_weight > best_weight:
                best_prefix = len(moves)
                best_weight = graph.cut_weight

            for neighbor, weight in graph.adj[vertex].items():
                if neighbor in gains:
                    if graph.partition[vertex] == graph.partition[neighbor]:
                        gains[neighbor] += 2 * weight
                    else:
                        gains[neighbor] -= 2 * weight

        for vertex in reversed(moves[best_prefix:]):
            graph.flip(vertex)
        if best_prefix == 0:
            return graph.cut_weight
