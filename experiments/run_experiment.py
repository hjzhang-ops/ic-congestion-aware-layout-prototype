"""Run a reproducible placement experiment."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
import pandas as pd

# Allow running from repository root without installing as a package.
REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.data_generator import generate_synthetic_problem, problem_to_tables
from src.baseline import random_wirelength_baseline
from src.model import CongestionAwareAnnealer
from src.evaluation import evaluate_layout
from src.visualization import plot_layout, plot_metric_comparison


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run congestion-aware IC layout prototype experiment.")
    parser.add_argument("--num-blocks", type=int, default=24)
    parser.add_argument("--num-nets", type=int, default=38)
    parser.add_argument("--grid-width", type=int, default=40)
    parser.add_argument("--grid-height", type=int, default=30)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--baseline-trials", type=int, default=200)
    parser.add_argument("--iterations", type=int, default=1500)
    parser.add_argument("--output-dir", type=str, default="outputs/default")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)

    problem = generate_synthetic_problem(
        num_blocks=args.num_blocks,
        num_nets=args.num_nets,
        grid_width=args.grid_width,
        grid_height=args.grid_height,
        seed=args.seed,
    )

    block_rows, net_rows = problem_to_tables(problem)
    pd.DataFrame(block_rows).to_csv(out / "blocks.csv", index=False)
    pd.DataFrame(net_rows).to_csv(out / "nets.csv", index=False)

    baseline = random_wirelength_baseline(problem, trials=args.baseline_trials, seed=args.seed)
    annealer = CongestionAwareAnnealer(problem, seed=args.seed + 1, iterations=args.iterations)
    improved, diagnostics = annealer.fit(initial=baseline)

    baseline_metrics = evaluate_layout(problem, baseline)
    improved_metrics = evaluate_layout(problem, improved)

    rows = []
    for metric, value in baseline_metrics.items():
        rows.append({"method": "baseline", "metric": metric, "value": value})
    for metric, value in improved_metrics.items():
        rows.append({"method": "improved", "metric": metric, "value": value})
    metrics = pd.DataFrame(rows)
    metrics.to_csv(out / "metrics.csv", index=False)

    plot_layout(problem, baseline, "Baseline: wirelength-only random search", out / "baseline_layout.png")
    plot_layout(problem, improved, "Improved: congestion-aware reward-shaped search", out / "improved_layout.png")
    plot_metric_comparison(metrics, out / "comparison.png")

    base_score = baseline_metrics["composite_score"]
    imp_score = improved_metrics["composite_score"]
    improvement = 100.0 * (base_score - imp_score) / base_score if base_score else 0.0

    summary = f"""Experiment summary
==================
Seed: {args.seed}
Blocks: {args.num_blocks}
Nets: {args.num_nets}

Baseline wirelength: {baseline_metrics['wirelength']:.3f}
Improved wirelength: {improved_metrics['wirelength']:.3f}
Baseline congestion: {baseline_metrics['congestion']:.3f}
Improved congestion: {improved_metrics['congestion']:.3f}
Baseline composite score: {baseline_metrics['composite_score']:.3f}
Improved composite score: {improved_metrics['composite_score']:.3f}
Composite score improvement: {improvement:.2f}%
Annealer acceptance rate: {diagnostics['acceptance_rate']:.3f}

Outputs written to: {out.resolve()}
"""
    (out / "summary.txt").write_text(summary, encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
