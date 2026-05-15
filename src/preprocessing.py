"""Preprocessing helpers for placement problems and layouts."""

from __future__ import annotations

from typing import Dict, Tuple
import numpy as np

from .data_generator import LayoutProblem

Placement = Dict[str, Tuple[int, int]]


def block_lookup(problem: LayoutProblem):
    """Return a dictionary from block id to block object."""
    return {block.block_id: block for block in problem.blocks}


def random_legal_placement(problem: LayoutProblem, rng: np.random.Generator, max_attempts: int = 5000) -> Placement:
    """Create a random non-overlapping placement using rejection sampling.

    This is sufficient for small laptop-scale synthetic instances. If rejection
    sampling fails, the function raises an error rather than silently returning
    an illegal layout.
    """
    placement: Placement = {}
    occupied = np.zeros((problem.grid_height, problem.grid_width), dtype=bool)

    # Place larger blocks first to reduce rejection failures.
    blocks = sorted(problem.blocks, key=lambda b: b.width * b.height, reverse=True)
    for block in blocks:
        placed = False
        for _ in range(max_attempts):
            x = int(rng.integers(0, problem.grid_width - block.width + 1))
            y = int(rng.integers(0, problem.grid_height - block.height + 1))
            region = occupied[y : y + block.height, x : x + block.width]
            if not region.any():
                occupied[y : y + block.height, x : x + block.width] = True
                placement[block.block_id] = (x, y)
                placed = True
                break
        if not placed:
            raise RuntimeError("Could not generate a legal random placement; try a larger grid.")
    return placement


def block_center(problem: LayoutProblem, placement: Placement, block_id: str) -> Tuple[float, float]:
    """Return the center coordinate of a placed block."""
    blocks = block_lookup(problem)
    block = blocks[block_id]
    x, y = placement[block_id]
    return x + block.width / 2.0, y + block.height / 2.0


def is_within_bounds(problem: LayoutProblem, placement: Placement) -> bool:
    """Check whether all blocks stay within the placement canvas."""
    blocks = block_lookup(problem)
    for block_id, (x, y) in placement.items():
        block = blocks[block_id]
        if x < 0 or y < 0 or x + block.width > problem.grid_width or y + block.height > problem.grid_height:
            return False
    return True
