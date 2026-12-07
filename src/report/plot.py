"""Plot median running time and solution quality from a benchmark CSV."""

import argparse
import csv
from math import ceil, floor, log10
from pathlib import Path

from reportlab.graphics import renderSVG
from reportlab.graphics.charts.lineplots import LinePlot
from reportlab.graphics.shapes import Drawing, Line, Rect, String
from reportlab.graphics.widgets.markers import makeMarker
from reportlab.lib.colors import HexColor, white

from run_experiments import ALGORITHM_NAMES, EXPERIMENTS, PROJECT_ROOT, summarize


STYLES = (("#2474AC", "FilledCircle"), ("#B05A24", "FilledSquare"), ("#097F6B", "FilledDiamond"), ("#7A3E9D", "FilledCross"))
INK = HexColor("#1F2937")


def add_chart(drawing, left, series, x_label, title, logarithmic=False):
    values = [y for points in series for _, y in points]
    x_ticks = sorted({x for points in series for x, _ in points})
    chart = LinePlot()
    chart.x, chart.y, chart.width, chart.height = left, 62, 348, 222
    chart.data = series
    chart.xValueAxis.valueSteps = x_ticks
    if x_label == "Edge probability":
        chart.xValueAxis.labelTextFormat = lambda exponent: f"{10 ** exponent:.2f}"
        x_label += " (log scale)"
    else:
        chart.xValueAxis.labelTextFormat = "%.0f"
    x_margin = (x_ticks[-1] - x_ticks[0]) * 0.04 or 0.05
    chart.xValueAxis.valueMin = x_ticks[0] - x_margin
    chart.xValueAxis.valueMax = x_ticks[-1] + x_margin

    y_axis = chart.yValueAxis
    if logarithmic:
        low, high = floor(min(values)), ceil(max(values))
        y_axis.valueSteps = list(range(low, max(high, low + 1) + 1))
        y_axis.labelTextFormat = lambda exponent: f"{10 ** exponent:g}"
    else:
        low = floor(min(values) / 5) * 5 if values else 0
        y_axis.valueSteps = list(range(min(low, 95), 101, 5))
        y_axis.labelTextFormat = "%.0f%%"
    y_axis.valueMin = y_axis.valueSteps[0] - 0.08
    y_axis.valueMax = y_axis.valueSteps[-1] + (0.08 if logarithmic else 0.5)
    y_axis.visibleGrid = True
    y_axis.gridStrokeColor = HexColor("#DCE2E8")
    y_axis.labels.dx = -6

    for index, (color, marker) in enumerate(STYLES):
        line = chart.lines[index]
        line.strokeColor = HexColor(color)
        line.strokeWidth = 1.5
        line.symbol = makeMarker(marker, size=5)
    drawing.add(chart)
    center = left + chart.width / 2
    drawing.add(String(center, 302, title, textAnchor="middle", fontName="Helvetica-Bold", fontSize=11, fillColor=INK))
    drawing.add(String(center, 28, x_label, textAnchor="middle", fontSize=10, fillColor=INK))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=PROJECT_ROOT / "results" / "results.csv")
    args = parser.parse_args()
    with args.input.open(newline="", encoding="utf-8") as source:
        summary = list(summarize(csv.DictReader(source)))
    if not summary:
        parser.error("the input CSV contains no benchmark rows")

    folder = args.input.parent / "figs"
    folder.mkdir(exist_ok=True)
    for experiment in sorted({key[0] for key, _ in summary}):
        quality_field = "optimality_ratio" if experiment == "E3" else "cut_fraction"
        x_index = 2 if experiment == "E2" else 1
        x_label = "Edge probability" if experiment == "E2" else "Vertices"
        quality_title = "Share of optimal cut" if experiment == "E3" else "Share of total edge weight"
        runtime, quality = [], []
        for name in ALGORITHM_NAMES:
            points = sorted((key[x_index], values) for key, values in summary
                            if key[0] == experiment and key[3] == name)
            if experiment == "E2":
                points = [(log10(x), values) for x, values in points]
            runtime.append([(x, log10(values["time_ms"])) for x, values in points])
            quality.append([(x, 100 * values[quality_field]) for x, values in points
                            if values[quality_field] is not None])

        drawing = Drawing(864, 390)
        drawing.add(Rect(0, 0, drawing.width, drawing.height, fillColor=white, strokeColor=None))
        drawing.add(String(432, 357, f"{experiment} — {EXPERIMENTS[experiment]}", textAnchor="middle",
                           fontName="Helvetica-Bold", fontSize=18, fillColor=INK))
        for index, (label, (color, _)) in enumerate(zip(ALGORITHM_NAMES.values(), STYLES)):
            left = 235 + index * 145
            drawing.add(Line(left, 332, left + 18, 332, strokeColor=HexColor(color), strokeWidth=2))
            drawing.add(String(left + 24, 328, label, fontSize=11, fillColor=INK))
        add_chart(drawing, 62, runtime, x_label, "Median running time (ms, log scale)", logarithmic=True)
        if any(quality):
            add_chart(drawing, 478, quality, x_label, quality_title)
        path = folder / f"{experiment.lower()}_comparison.svg"
        renderSVG.drawToFile(drawing, str(path))
        print(f"Wrote {path}")


if __name__ == "__main__":
    main()
