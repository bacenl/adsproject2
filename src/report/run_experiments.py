"""Compare the three Max-Cut searches and write CSV, settings, and a summary."""

import argparse
import csv
import json
import platform
import sys
from collections import defaultdict
from functools import partial
from math import isfinite
from pathlib import Path
from random import Random
from statistics import median
from time import perf_counter_ns


PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT / "src" / "main"))

from algorithms.epsilon_search import epsilon_search
from algorithms.greedy import greedy
from algorithms.kernighan_lin import kernighan_lin
from algorithms.local_search import local_search
from generators import cut_weight, edges_of, exact_max_cut, generate
from graph_io import graph_path, read_graph


EXPERIMENTS = {
    "E1": "Vary vertex count",
    "E2": "Vary edge density",
    "E3": "Compare with exact optimum",
}
ALGORITHM_NAMES = {
    "local": "Basic local search",
    "epsilon": "Epsilon search",
    "kl": "Kernighan–Lin",
    "greedy": "Greedy (bonus)",
}


def settings(experiment, quick):
    if experiment == "E1":
        sizes = (30, 60, 120) if quick else (50, 100, 200, 400, 800)
        return [(n, 0.15) for n in sizes]
    if experiment == "E2":
        densities = (0.05, 0.25, 0.75) if quick else (0.02, 0.05, 0.15, 0.35, 0.75)
        return [(60 if quick else 150, density) for density in densities]
    sizes = (8, 10) if quick else (8, 12, 16)
    return [(n, 0.5) for n in sizes]


def benchmark(experiment, n, density, seed, repeats, epsilon, data_dir=None):
    if data_dir is None:
        graph = generate(n, density, seed)
    else:
        graph = read_graph(graph_path(data_dir, experiment, n, density, seed))
    edges = edges_of(graph)
    total = sum(weight for _, _, weight in edges)
    optimum = exact_max_cut(n, edges) if experiment == "E3" else None
    rng = Random(f"partition:{seed}")
    initial = [bool(rng.getrandbits(1)) for _ in range(n)]
    initial_weight = cut_weight(edges, initial)
    solvers = {
        "local": local_search,
        "epsilon": partial(epsilon_search, epsilon=epsilon),
        "kl": kernighan_lin,
        "greedy": greedy,
    }
    timings = {name: [] for name in solvers}
    scores = {}

    # Rotate the execution order to share any timing effect from going first.
    names = list(solvers)
    for repeat in range(repeats):
        offset = (seed + repeat) % len(names)
        for name in names[offset:] + names[:offset]:
            graph.reset_partition(initial)
            start = perf_counter_ns()
            score = solvers[name](graph)
            timings[name].append(perf_counter_ns() - start)
            if score != graph.cut_weight or score != cut_weight(edges, graph.partition):
                raise RuntimeError(f"{name} returned an inconsistent cut for {experiment}, n={n}, seed={seed}")
            upper_bound = total if optimum is None else optimum
            # Greedy builds its own cut, so it need not beat the random starting cut.
            lower_bound = 0 if name == "greedy" else initial_weight
            if not lower_bound <= score <= upper_bound or scores.get(name, score) != score:
                raise RuntimeError(f"{name} returned an invalid or changing score for {experiment}, n={n}, seed={seed}")
            scores[name] = score

    for name in names:
        score = scores[name]
        yield {
            "experiment": experiment,
            "vertices": n,
            "edge_probability": density,
            "edges": len(edges),
            "seed": seed,
            "algorithm": name,
            "epsilon": epsilon if name == "epsilon" else None,
            "initial_cut_weight": initial_weight,
            "cut_weight": score,
            "total_edge_weight": total,
            "cut_fraction": score / total if total else None,
            "optimal_cut_weight": optimum,
            "optimality_ratio": (score / optimum if optimum else 1.0) if optimum is not None else None,
            "time_ms": median(timings[name]) / 1_000_000,
        }


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        key = (row["experiment"], int(row["vertices"]), float(row["edge_probability"]), row["algorithm"])
        groups[key].append(row)

    for key, group in sorted(groups.items()):
        medians = {}
        for field in ("cut_weight", "cut_fraction", "optimality_ratio", "time_ms"):
            values = [float(row[field]) for row in group if row[field] not in (None, "")]
            medians[field] = median(values) if values else None
        yield key, medians


def write_summary(path, rows):
    experiment = None
    with path.open("w", encoding="utf-8") as output:
        print("Medians across seeded graphs. Each graph's time is the median of repeated runs.", file=output)
        for (current, n, density, name), values in summarize(rows):
            if current != experiment:
                experiment = current
                print(f"\n{experiment} — {EXPERIMENTS[experiment]}", file=output)
                print(f"{'Vertices':>8} {'Edge prob.':>10} {'Algorithm':<20} {'Cut weight':>10} "
                      f"{'% of total':>10} {'% of optimum':>12} {'Time (ms)':>12}", file=output)
            fraction = values["cut_fraction"]
            ratio = values["optimality_ratio"]
            total_pct = f"{fraction:.2%}" if fraction is not None else "–"
            optimum_pct = f"{ratio:.2%}" if ratio is not None else "–"
            print(f"{n:>8} {density:>10.2f} {ALGORITHM_NAMES[name]:<20} {values['cut_weight']:>10.1f} "
                  f"{total_pct:>10} {optimum_pct:>12} {values['time_ms']:>12.4f}", file=output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--quick", action="store_true", help="use smaller graphs and two seeds by default")
    parser.add_argument("--seeds", type=int, help="number of graphs per setting (default: 5)")
    parser.add_argument("--repeats", type=int, default=3, help="timed runs per algorithm on each graph")
    parser.add_argument("--epsilon", type=float, default=0.2, help="epsilon threshold parameter")
    parser.add_argument("--only", default=",".join(EXPERIMENTS), help="comma-separated experiment IDs")
    parser.add_argument("--data", type=Path, help="read graphs from edge-list files made by export_graphs.py instead of generating them")
    parser.add_argument("--out", type=Path, default=PROJECT_ROOT / "results" / "results.csv")
    args = parser.parse_args()
    selected = {name.strip().upper() for name in args.only.split(",")}
    if selected - EXPERIMENTS.keys():
        parser.error("--only must contain experiment IDs E1, E2, or E3")
    seeds = args.seeds if args.seeds is not None else (2 if args.quick else 5)
    if seeds < 1 or args.repeats < 1:
        parser.error("--seeds and --repeats must be positive")
    if not isfinite(args.epsilon) or args.epsilon < 0:
        parser.error("--epsilon must be finite and nonnegative")
    if args.out.suffix.lower() != ".csv":
        parser.error("--out must name a .csv file")

    rows = []
    for experiment in sorted(selected):
        for n, density in settings(experiment, args.quick):
            for seed in range(seeds):
                rows.extend(benchmark(experiment, n, density, seed, args.repeats, args.epsilon, args.data))
            print(f"{experiment}  n={n}  edge probability={density:.2f}", flush=True)

    folder = args.out.parent
    folder.mkdir(parents=True, exist_ok=True)
    with args.out.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    metadata = {
        "python": sys.version,
        "platform": platform.platform(),
        "processor": platform.processor(),
        "experiments": sorted(selected),
        "quick": args.quick,
        "seed_count": seeds,
        "repeats": args.repeats,
        "epsilon": args.epsilon,
        "graph_source": f"edge-list files in {args.data}" if args.data else "generated from seeds",
        "edge_weight_range": [1, 100],
        "timing": "median of solver-only wall-clock runs, measured with perf_counter_ns",
    }
    (folder / "env.json").write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    write_summary(folder / "summary.txt", rows)
    print(f"Wrote {len(rows)} rows to {args.out}")


if __name__ == "__main__":
    main()
