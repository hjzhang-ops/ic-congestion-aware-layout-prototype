"""Baseline placement method."""

from __future__ import annotations

import numpy as np

from .data_generator import LayoutProblem
from .preprocessing import Placement, random_legal_placement
from .evaluation import half_perimeter_wirelength


def random_wirelength_baseline(problem: LayoutProblem, trials: int = 200, seed: int = 42) -> Placement:
    """Best-of-N random legal placement selected by wirelength.

    The baseline intentionally ignores congestion. This creates a simple point
    of comparison for the congestion-aware improved method.
    """
    rng = np.random.default_rng(seed)
    best = None
    best_score = float("inf")
    for _ in range(trials):
        placement = random_legal_placement(problem, rng)
        score = half_perimeter_wirelength(problem, placement)
        if score < best_score:
            best_score = score
            best = placement
    assert best is not None
    return best
