"""Evaluation metrics for synthetic IC macro placement."""

from __future__ import annotations

from typing import Dict
import numpy as np

from .data_generator import LayoutProblem
from .preprocessing import Placement, block_center, block_lookup, is_within_bounds


def half_perimeter_wirelength(problem: LayoutProblem, placement: Placement) -> float:
    """Compute hypergraph half-perimeter wirelength across all nets."""
    total = 0.0
    for net in problem.nets:
        centers = [block_center(problem, placement, pin) for pin in net.pins]
        xs = [c[0] for c in centers]
        ys = [c[1] for c in centers]
        total += (max(xs) - min(xs)) + (max(ys) - min(ys))
    return float(total)


def overlap_area(problem: LayoutProblem, placement: Placement) -> int:
    """Return total overlapping occupied cell count beyond single occupancy."""
    grid = np.zeros((problem.grid_height, problem.grid_width), dtype=int)
    blocks = block_lookup(problem)
    penalty = 0
    for block_id, (x, y) in placement.items():
        block = blocks[block_id]
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(problem.grid_width, x + block.width), min(problem.grid_height, y + block.height)
        if x0 < x1 and y0 < y1:
            grid[y0:y1, x0:x1] += 1
        # Count out-of-bounds area as a penalty too.
        legal_area = max(0, x1 - x0) * max(0, y1 - y0)
        penalty += block.width * block.height - legal_area
    penalty += int(np.maximum(grid - 1, 0).sum())
    return penalty


def boundary_penalty(problem: LayoutProblem, placement: Placement) -> int:
    """Measure how much block area violates canvas boundaries."""
    blocks = block_lookup(problem)
    penalty = 0
    for block_id, (x, y) in placement.items():
        block = blocks[block_id]
        if x < 0:
            penalty += abs(x) * block.height
        if y < 0:
            penalty += abs(y) * block.width
        if x + block.width > problem.grid_width:
            penalty += (x + block.width - problem.grid_width) * block.height
        if y + block.height > problem.grid_height:
            penalty += (y + block.height - problem.grid_height) * block.width
    return int(penalty)


def congestion_score(problem: LayoutProblem, placement: Placement, bins_x: int = 10, bins_y: int = 8, capacity: float = 4.0) -> float:
    """Estimate routing congestion using net bounding-box demand over coarse bins.

    For each net, every bin touched by the net bounding box receives demand
    inversely proportional to the bounding-box area. Congestion is the total
    demand exceeding bin capacity.
    """
    demand = np.zeros((bins_y, bins_x), dtype=float)
    bin_w = problem.grid_width / bins_x
    bin_h = problem.grid_height / bins_y

    for net in problem.nets:
        centers = [block_center(problem, placement, pin) for pin in net.pins]
        xs = [c[0] for c in centers]
        ys = [c[1] for c in centers]
        min_bx = max(0, int(min(xs) // bin_w))
        max_bx = min(bins_x - 1, int(max(xs) // bin_w))
        min_by = max(0, int(min(ys) // bin_h))
        max_by = min(bins_y - 1, int(max(ys) // bin_h))
        touched = (max_bx - min_bx + 1) * (max_by - min_by + 1)
        demand[min_by : max_by + 1, min_bx : max_bx + 1] += len(net.pins) / max(touched, 1)

    overflow = np.maximum(demand - capacity, 0.0)
    return float(overflow.sum())


def composite_score(
    problem: LayoutProblem,
    placement: Placement,
    congestion_weight: float = 8.0,
    overlap_weight: float = 1000.0,
    boundary_weight: float = 1000.0,
) -> float:
    """Compute the multi-objective score used by the improved method."""
    return float(
        half_perimeter_wirelength(problem, placement)
        + congestion_weight * congestion_score(problem, placement)
        + overlap_weight * overlap_area(problem, placement)
        + boundary_weight * boundary_penalty(problem, placement)
    )


def evaluate_layout(problem: LayoutProblem, placement: Placement) -> Dict[str, float]:
    """Return a compact set of layout quality metrics."""
    return {
        "wirelength": half_perimeter_wirelength(problem, placement),
        "congestion": congestion_score(problem, placement),
        "overlap_area": float(overlap_area(problem, placement)),
        "boundary_penalty": float(boundary_penalty(problem, placement)),
        "is_within_bounds": float(is_within_bounds(problem, placement)),
        "composite_score": composite_score(problem, placement),
    }
