from collections import defaultdict


class Graph:
    """Store an undirected graph and its current cut.

    Change the partition through flip or reset_partition to keep the cut weight in sync.
    """

    def __init__(self, size: int):
        self.adj: defaultdict[int, dict[int, int]] = defaultdict(dict)
        self.size = size
        self.partition = [False for _ in range(size)]
        self.cut_weight = 0

    def add_edge(self, start: int, end: int, weight: int) -> None:
        if not (0 <= start < self.size and 0 <= end < self.size):
            return

        if start == end:
            return

        if self.partition[start] != self.partition[end]:
            self.cut_weight += weight - self.get_edge(start, end)
        self.adj[start][end] = weight
        self.adj[end][start] = weight

    def get_edge(self, start: int, end: int) -> int:
        return self.adj.get(start, {}).get(end, 0)

    def get_gain(self, node: int) -> int:
        partition_side = self.partition[node]
        in_sum, out_sum = 0, 0

        for neighbor, weight in self.adj.get(node, {}).items():
            if self.partition[neighbor] == partition_side:
                in_sum += weight
            else:
                out_sum += weight
        return in_sum - out_sum

    def flip(self, node: int) -> None:
        self.cut_weight += self.get_gain(node)
        self.partition[node] = not self.partition[node]

    def reset_partition(self, partition: list[bool] | None = None) -> None:
        if partition is None:
            partition = [False for _ in range(self.size)]
        if len(partition) != self.size:
            raise ValueError("partition must have one entry per vertex")

        self.partition = list(partition)
        self.cut_weight = sum(
            weight
            for start, neighbors in self.adj.items()
            for end, weight in neighbors.items()
            if start < end and self.partition[start] != self.partition[end]
        )
