from common import Graph


def greedy(graph: Graph) -> int:
    graph.reset_partition()  # every vertex on the False side; this array is the greedy result
    placed = [False] * graph.size
    for vertex in range(graph.size):
        weight_to_true = weight_to_false = 0
        for neighbor, weight in graph.adj.get(vertex, {}).items():
            if placed[neighbor]:
                if graph.partition[neighbor]:
                    weight_to_true += weight
                else:
                    weight_to_false += weight
        # Putting the vertex on the True side cuts its edges to False neighbors.
        if weight_to_false > weight_to_true:
            graph.flip(vertex)
        placed[vertex] = True
    return graph.cut_weight
