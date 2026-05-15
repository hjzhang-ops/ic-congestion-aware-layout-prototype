"""Improved congestion-aware placement model.

This module uses simulated annealing rather than a heavy deep-learning stack.
The objective is inspired by reward shaping: wirelength remains important, but
congestion receives an explicit penalty so the search can favor more routable
placements even when wirelength differences are small.
"""

from __future__ import annotations

from typing import Dict, Tuple
import math
import copy
import numpy as np

from .data_generator import LayoutProblem
from .preprocessing import Placement, random_legal_placement, block_lookup
from .evaluation import composite_score


class CongestionAwareAnnealer:
    """Small simulated annealing optimizer for macro placement."""

    def __init__(
        self,
        problem: LayoutProblem,
        seed: int = 42,
        iterations: int = 1500,
        start_temp: float = 15.0,
        end_temp: float = 0.1,
        max_step: int = 5,
        congestion_weight: float = 8.0,
    ) -> None:
        self.problem = problem
        self.rng = np.random.default_rng(seed)
        self.iterations = iterations
        self.start_temp = start_temp
        self.end_temp = end_temp
        self.max_step = max_step
        self.congestion_weight = congestion_weight
        self.blocks = block_lookup(problem)

    def _temperature(self, iteration: int) -> float:
        ratio = iteration / max(self.iterations - 1, 1)
        return self.start_temp * ((self.end_temp / self.start_temp) ** ratio)

    def _propose(self, placement: Placement) -> Placement:
        """Move one block by a small random offset."""
        candidate = dict(placement)
        block_id = self.rng.choice(list(candidate.keys()))
        block = self.blocks[block_id]
        x, y = candidate[block_id]
        dx = int(self.rng.integers(-self.max_step, self.max_step + 1))
        dy = int(self.rng.integers(-self.max_step, self.max_step + 1))
        nx = int(np.clip(x + dx, 0, self.problem.grid_width - block.width))
        ny = int(np.clip(y + dy, 0, self.problem.grid_height - block.height))
        candidate[block_id] = (nx, ny)
        return candidate

    def fit(self, initial: Placement | None = None) -> Tuple[Placement, Dict[str, float]]:
        """Run annealing and return the best placement and training diagnostics."""
        current = initial if initial is not None else random_legal_placement(self.problem, self.rng)
        current_score = composite_score(self.problem, current, congestion_weight=self.congestion_weight)
        best = dict(current)
        best_score = current_score
        accepted = 0

        for i in range(self.iterations):
            temp = self._temperature(i)
            candidate = self._propose(current)
            candidate_score = composite_score(self.problem, candidate, congestion_weight=self.congestion_weight)
            delta = candidate_score - current_score
            accept = delta <= 0 or self.rng.random() < math.exp(-delta / max(temp, 1e-9))
            if accept:
                current = candidate
                current_score = candidate_score
                accepted += 1
                if candidate_score < best_score:
                    best = dict(candidate)
                    best_score = candidate_score

        diagnostics = {
            "best_score": float(best_score),
            "acceptance_rate": accepted / max(self.iterations, 1),
            "iterations": float(self.iterations),
        }
        return best, diagnostics
