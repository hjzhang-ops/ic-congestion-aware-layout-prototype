# IC Congestion-Aware Layout Prototype

A lightweight research prototype for testing whether congestion-aware reward shaping can improve early-stage integrated circuit macro placement on synthetic netlists.

This repository is intentionally narrow: it does **not** attempt to be a production EDA tool. It provides a reproducible laptop-scale experiment with a baseline placer, an improved congestion-aware method, evaluation metrics, and visualizations.

## Project overview

Modern physical design flows must balance competing layout objectives such as wirelength, routability, and spatial compactness. This prototype studies a small version of that problem: placing rectangular circuit blocks on a 2D grid while minimizing both estimated wirelength and routing congestion.

The repository compares:

1. **Baseline method**: random legal placement with best-of-N selection by wirelength.
2. **Improved method**: reward-shaped simulated annealing that optimizes a multi-objective score combining wirelength, congestion, overlap penalty, and boundary penalty.

The experiment uses synthetic circuit netlists generated locally, so it can run without proprietary design data.

## Research problem

**Narrow research problem:** Can a congestion-aware multi-objective reward function improve early macro-placement quality compared with a wirelength-only baseline on synthetic integrated-circuit netlists?

The key question is not whether this prototype replaces industrial placers. It asks whether a compact, reproducible implementation can show the measurable effect of congestion-aware reward shaping under controlled synthetic conditions.

## Why the topic matters

In chip physical layout, early placement decisions influence downstream routing pressure, timing closure effort, and electromagnetic compatibility constraints. Wirelength is useful but incomplete: a placement with short total wirelength may still concentrate connections through a small region and create routing bottlenecks. A congestion-aware objective provides a practical way to test trade-offs before moving to heavier reinforcement-learning or commercial EDA settings.

## Repository structure

```text
ic-congestion-aware-layout-prototype/
├── README.md
├── requirements.txt
├── LICENSE
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── data_generator.py
│   ├── preprocessing.py
│   ├── baseline.py
│   ├── model.py
│   ├── evaluation.py
│   └── visualization.py
├── experiments/
│   └── run_experiment.py
├── docs/
│   ├── methodology.md
│   ├── limitations.md
│   └── research_positioning.md
└── tests/
    └── test_basic.py
```

## Installation

```bash
git clone <this-repository-url>
cd ic-congestion-aware-layout-prototype
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Quick start

Run the default experiment:

```bash
python experiments/run_experiment.py
```

Optional arguments:

```bash
python experiments/run_experiment.py --num-blocks 24 --num-nets 38 --seed 7 --output-dir outputs/demo
```

Run tests:

```bash
python -m pytest tests
```

## Methodology summary

The experiment generates a synthetic macro-placement problem with rectangular blocks and hyperedges representing nets. It then places the blocks on a fixed grid.

The baseline samples multiple random legal placements and keeps the one with the lowest half-perimeter wirelength. The improved method starts from a legal random placement and applies simulated annealing moves. Its objective is a reward-shaped score:

```text
score = wirelength + congestion_weight * congestion + overlap_weight * overlap_penalty + boundary_weight * boundary_penalty
```

Congestion is estimated by routing each net bounding box across coarse grid cells and measuring excess demand over a configurable capacity. This is a simplified proxy for routability, not a replacement for detailed routing.

## Example output

After running the experiment, the output directory contains:

```text
metrics.csv
summary.txt
baseline_layout.png
improved_layout.png
comparison.png
```

Example summary format:

```text
Baseline wirelength: 126.50
Improved wirelength: 118.25
Baseline congestion: 42.00
Improved congestion: 24.00
Composite score improvement: 31.8%
```

Exact values vary with the random seed and experiment size.

## Limitations

This is a research prototype using synthetic data and simplified routing estimates. It does not model timing, real design-rule constraints, power delivery networks, clock trees, cell legalization, industrial file formats, or signoff-quality electromagnetic effects.

## Future work

Future extensions could include public benchmark integration, richer congestion estimation, timing-aware objectives, multi-seed statistical evaluation, and a small reinforcement-learning policy trained over the same environment.

## Disclaimer

This repository is a research prototype. It is intended to demonstrate a reproducible technical implementation of a focused research idea and should not be treated as a production physical-design tool.
