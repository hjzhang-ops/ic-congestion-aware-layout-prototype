# Methodology

## Research question

This prototype asks whether a congestion-aware multi-objective reward can improve early macro-placement quality compared with a wirelength-only baseline on synthetic integrated-circuit netlists.

## Synthetic data

The data generator creates a small rectangular placement canvas, macro blocks, and hyperedges representing nets. Some blocks are intentionally sampled as high-connectivity hubs to resemble buses, controllers, memory interfaces, or shared communication modules in a simplified circuit graph.

Synthetic data is used because proprietary EDA benchmarks often require licensing or format-specific tooling. The goal here is controlled reproducibility rather than benchmark leadership.

## Baseline

The baseline uses best-of-N random legal placements. Each candidate is non-overlapping and within the layout boundary. The selected baseline minimizes half-perimeter wirelength only.

This baseline is simple but meaningful: it reflects an objective that is common in early placement while ignoring routability pressure.

## Improved method

The improved method uses simulated annealing with a reward-shaped objective. It starts from the baseline placement and proposes small block moves. Candidate placements are accepted based on annealing temperature and score change.

The score combines:

- half-perimeter wirelength,
- estimated congestion overflow,
- overlap penalty,
- boundary penalty.

The congestion estimate uses coarse routing bins. Each net contributes demand to the bins touched by its bounding box. Overflow above capacity is summed across bins.

## Metrics

The experiment reports:

- `wirelength`: total half-perimeter wirelength across nets,
- `congestion`: coarse-bin congestion overflow,
- `overlap_area`: illegal overlap area,
- `boundary_penalty`: out-of-bounds penalty,
- `composite_score`: weighted score used by the improved method.

Lower values are better for all continuous metrics.

## Reproducibility

The experiment accepts a random seed and stores generated blocks, generated nets, metrics, plots, and a text summary in the output directory. The default run is designed to finish within a few minutes on a laptop.
