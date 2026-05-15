"""Visualization utilities for placement experiments."""

from __future__ import annotations

from pathlib import Path
from typing import Dict
import matplotlib.pyplot as plt
import pandas as pd

from .data_generator import LayoutProblem
from .preprocessing import Placement, block_lookup, block_center


def plot_layout(problem: LayoutProblem, placement: Placement, title: str, output_path: str | Path) -> None:
    """Draw block rectangles and approximate net bounding boxes."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    blocks = block_lookup(problem)

    fig, ax = plt.subplots(figsize=(8, 6))
    ax.set_xlim(0, problem.grid_width)
    ax.set_ylim(0, problem.grid_height)
    ax.set_aspect("equal")
    ax.set_title(title)
    ax.set_xlabel("x")
    ax.set_ylabel("y")

    for net in problem.nets[: min(25, len(problem.nets))]:
        centers = [block_center(problem, placement, pin) for pin in net.pins]
        xs = [c[0] for c in centers]
        ys = [c[1] for c in centers]
        ax.plot([min(xs), max(xs), max(xs), min(xs), min(xs)], [min(ys), min(ys), max(ys), max(ys), min(ys)], alpha=0.08)

    for block_id, (x, y) in placement.items():
        block = blocks[block_id]
        rect = plt.Rectangle((x, y), block.width, block.height, fill=False, linewidth=1.5)
        ax.add_patch(rect)
        ax.text(x + block.width / 2, y + block.height / 2, block_id, ha="center", va="center", fontsize=8)

    fig.tight_layout()
    fig.savefig(output_path, dpi=160)
    plt.close(fig)


def plot_metric_comparison(metrics: pd.DataFrame, output_path: str | Path) -> None:
    """Create a bar chart comparing baseline and improved metrics."""
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plot_df = metrics[metrics["metric"].isin(["wirelength", "congestion", "composite_score"])]
    pivot = plot_df.pivot(index="metric", columns="method", values="value")
    ax = pivot.plot(kind="bar", figsize=(8, 5))
    ax.set_title("Placement metric comparison")
    ax.set_ylabel("Metric value lower is better")
    ax.set_xlabel("Metric")
    fig = ax.get_figure()
    fig.tight_layout()
    fig.savefig(output_path, dpi=160)
    plt.close(fig)
