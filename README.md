# Max-Cut experiments

Max-Cut splits the vertices of a graph into two groups. The cut weight is the sum of the weights of edges that connect the two groups. A larger cut weight is better.

| Algorithm | How it moves vertices |
| --- | --- |
| Basic local search | Moves the first vertex that increases the cut weight. Stops when no single move helps. |
| Epsilon search | Uses the same search order and only moves a vertex if the increase exceeds `2 * epsilon * cut_weight / vertex_count`. The default epsilon is `0.2`. |
| Kernighan–Lin | Tries the best available move at each step of a pass, even if it lowers the cut weight. Each vertex can move once per pass. The algorithm keeps the initial sequence of moves that produced the highest cut weight, then undoes the rest. It stops when a pass finds no improvement. |

The Kernighan–Lin code uses single-vertex moves because the Max-Cut groups can be different sizes. The classic balanced version swaps two vertices per move to preserve group sizes.

## Run from the project folder

Use Python 3.10 or newer. The benchmark and tests use the Python standard library.

```powershell
python -B src/main/main.py
$env:PYTHONPATH = 'src/main'
python -B -m unittest discover -s tests -v
python -B src/report/run_experiments.py --quick --out .scratch/quick/results.csv
python -B src/report/run_experiments.py
```

The full run writes `results/results.csv`, `results/summary.txt`, and `results/env.json`. Use `--only E1,E3`, `--seeds 10`, `--repeats 5`, or `--epsilon 0.1` to change the run. Use `--out` with a different folder to keep two runs side by side. To generate an SVG figure per experiment, install ReportLab in your Python environment and run `python -B src/report/plot.py`. It reads the existing CSV and writes to `results/figs/`. Use `--input` to plot a different CSV.

## What the experiments measure

| Experiment | Setup | Quality measure in figures |
| --- | --- | --- |
| E1 | Vary vertex count at fixed edge probability. | Cut weight divided by total edge weight. |
| E2 | Vary edge probability at fixed vertex count. | Cut weight divided by total edge weight. |
| E3 | Test small graphs whose optimal cuts can be found by checking all distinct splits. | Cut weight divided by the optimum. A score of 100% reaches the optimum. |

Each possible edge is included independently with the experiment's edge probability, and its weight is an integer from 1 to 100. Each setting uses five repeatable random graphs by default. All three algorithms start from the same randomly chosen split for each graph. The quality percentage in E1 and E2 measures how much edge weight the algorithm cuts. Only E3 determines the gap from the optimum.

The timer measures only the search. It excludes graph generation, resetting the split, verifying the cut, and finding the optimum. Each CSV row gives the median time of three runs by default for one algorithm on one graph. The text summary and plots take the median across graphs.
