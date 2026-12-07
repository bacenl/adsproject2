"""Write every benchmark graph to data/ as an edge list (the submission needs the test data)."""

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src" / "main"))

from generators import generate
from graph_io import graph_path, write_graph
from run_experiments import EXPERIMENTS, settings

FORMAT_NOTE = """# Benchmark graphs

One file per graph, grouped by experiment: `E1/n0800_p0.15_seed3.txt` is the graph with
800 vertices, edge probability 0.15 and seed 3 (see the main README for E1, E2 and E3).

File format: the first line is `n m` (vertex count and edge count). Each of the next m
lines is `u v weight` with vertices numbered 0..n-1, u < v, and an integer weight in 1..100.
Isolated vertices have no line, so n in the header is what counts.

Regenerate with `python -B src/report/export_graphs.py`. Run the benchmark on these files
with `python -B src/report/run_experiments.py --data data`.
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="export only the quick-run graphs")
    parser.add_argument("--seeds", type=int, help="graphs per setting (default: 5, or 2 with --quick)")
    parser.add_argument("--only", default=",".join(EXPERIMENTS), help="comma-separated experiment IDs")
    parser.add_argument("--out", type=Path, default=PROJECT_ROOT / "data")
    args = parser.parse_args()
    selected = {name.strip().upper() for name in args.only.split(",")}
    if selected - EXPERIMENTS.keys():
        parser.error("--only must contain experiment IDs E1, E2, or E3")
    seeds = args.seeds if args.seeds is not None else (2 if args.quick else 5)
    if seeds < 1:
        parser.error("--seeds must be positive")

    count = 0
    for experiment in sorted(selected):
        for n, density in settings(experiment, args.quick):
            for seed in range(seeds):
                write_graph(generate(n, density, seed), graph_path(args.out, experiment, n, density, seed))
                count += 1
    args.out.mkdir(parents=True, exist_ok=True)
    (args.out / "README.md").write_text(FORMAT_NOTE, encoding="utf-8")
    print(f"Wrote {count} graphs to {args.out}")


if __name__ == "__main__":
    main()
