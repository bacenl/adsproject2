# Benchmark graphs

One file per graph, grouped by experiment: `E1/n0800_p0.15_seed3.txt` is the graph with
800 vertices, edge probability 0.15 and seed 3 (see the main README for E1, E2 and E3).

File format: the first line is `n m` (vertex count and edge count). Each of the next m
lines is `u v weight` with vertices numbered 0..n-1, u < v, and an integer weight in 1..100.
Isolated vertices have no line, so n in the header is what counts.

Regenerate with `python -B src/report/export_graphs.py`. Run the benchmark on these files
with `python -B src/report/run_experiments.py --data data`.
