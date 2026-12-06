import time

from algorithms.epsilon_search import epsilon_search
from algorithms.kernighan_lin import kernighan_lin
from algorithms.local_search import local_search
from common import Graph


def main() -> None:
    graph = Graph(4)
    graph.add_edge(0, 1, 10)
    graph.add_edge(2, 3, 1)
    initial_partition = [False for _ in range(graph.size)]
    epsilon = 0.2

    graph.reset_partition(initial_partition)
    start = time.perf_counter()
    cut_weight = local_search(graph)
    elapsed = time.perf_counter() - start
    print(
        f"Basic local search | cut weight {cut_weight}, "
        f"partition {graph.partition}, time {elapsed:.6f} s"
    )

    graph.reset_partition(initial_partition)
    start = time.perf_counter()
    cut_weight = epsilon_search(graph, epsilon)
    elapsed = time.perf_counter() - start
    print(
        f"Epsilon search ({epsilon}) | cut weight {cut_weight}, "
        f"partition {graph.partition}, time {elapsed:.6f} s"
    )

    graph.reset_partition(initial_partition)
    start = time.perf_counter()
    cut_weight = kernighan_lin(graph)
    elapsed = time.perf_counter() - start
    print(
        f"Kernighan-Lin | cut weight {cut_weight}, "
        f"partition {graph.partition}, time {elapsed:.6f} s"
    )


if __name__ == "__main__":
    main()
