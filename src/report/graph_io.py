"""Write and read graphs as plain-text edge lists, so the test data can be stored."""

from pathlib import Path

from common import Graph
from generators import edges_of


def graph_path(root, experiment: str, n: int, density: float, seed: int) -> Path:
    """Return the file that holds one benchmark graph, e.g. data/E1/n0800_p0.15_seed3.txt."""
    return Path(root) / experiment / f"n{n:04d}_p{density:.2f}_seed{seed}.txt"


def write_graph(graph: Graph, path: Path) -> None:
    """Write 'n m' on the first line, then one 'u v weight' line per edge (u < v, sorted).

    Sorted order matters: generate() adds edges in this order, so a graph read back
    has the same adjacency order, and the searches that scan vertices in dictionary
    order behave exactly as they did on the generated graph.
    """
    edges = sorted(edges_of(graph))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as output:
        output.write(f"{graph.size} {len(edges)}\n")
        for start, end, weight in edges:
            output.write(f"{start} {end} {weight}\n")


def read_graph(path: Path) -> Graph:
    """Read a graph written by write_graph."""
    with Path(path).open(encoding="utf-8") as source:
        size, expected = (int(token) for token in source.readline().split())
        graph = Graph(size)
        count = 0
        for line in source:
            if line.strip():
                start, end, weight = (int(token) for token in line.split())
                graph.add_edge(start, end, weight)
                count += 1
    if count != expected:
        raise ValueError(f"{path}: header says {expected} edges but the file has {count}")
    return graph
