# Limitations

This repository is intentionally small and should be interpreted as a research prototype.

## Simplified physical design model

The placement canvas is a coarse grid. The prototype does not model standard-cell placement, legalization, routing layers, clock trees, power grids, timing closure, or design-rule checks.

## Synthetic data

The generated netlists are useful for controlled experiments but do not capture all structural properties of real industrial designs. Results should not be generalized without testing on public or licensed benchmarks.

## Approximate congestion

Congestion is estimated from net bounding boxes over coarse bins. This is a routability proxy, not a detailed router. It can identify concentrated connectivity but cannot predict final routing success.

## No heavy reinforcement learning

The improved method is reward-shaped simulated annealing rather than a trained deep reinforcement-learning policy. This choice keeps the repository lightweight and reproducible. It also means the project demonstrates the objective-design idea rather than full DRL training.

## Limited statistical scope

The default experiment runs one seed. More serious empirical evaluation should run multiple seeds, problem sizes, and ablation settings.
