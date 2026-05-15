"""Synthetic IC macro-placement data generator.

The generator creates rectangular blocks and multi-pin nets. It avoids using
proprietary EDA data while preserving enough structure for placement research:
block sizes vary, nets have local and global fanout, and a few hub blocks appear
in many nets.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Dict, Tuple
import numpy as np


@dataclass(frozen=True)
class Block:
    """A rectangular macro block."""

    block_id: str
    width: int
    height: int


@dataclass(frozen=True)
class Net:
    """A hyperedge connecting multiple blocks."""

    net_id: str
    pins: Tuple[str, ...]


@dataclass(frozen=True)
class LayoutProblem:
    """Container for a generated placement instance."""

    blocks: Tuple[Block, ...]
    nets: Tuple[Net, ...]
    grid_width: int
    grid_height: int


def generate_synthetic_problem(
    num_blocks: int = 24,
    num_nets: int = 38,
    grid_width: int = 40,
    grid_height: int = 30,
    seed: int = 42,
) -> LayoutProblem:
    """Generate a reproducible synthetic placement problem.

    Args:
        num_blocks: Number of rectangular macro blocks.
        num_nets: Number of hyperedges connecting blocks.
        grid_width: Placement canvas width.
        grid_height: Placement canvas height.
        seed: Random seed.

    Returns:
        LayoutProblem with blocks, nets, and canvas dimensions.
    """
    if num_blocks < 4:
        raise ValueError("num_blocks must be at least 4")
    if num_nets < 1:
        raise ValueError("num_nets must be positive")

    rng = np.random.default_rng(seed)
    blocks: List[Block] = []
    for i in range(num_blocks):
        # Small macro-like rectangles. Keep total area below canvas area.
        width = int(rng.integers(2, 6))
        height = int(rng.integers(2, 5))
        blocks.append(Block(block_id=f"B{i:02d}", width=width, height=height))

    block_ids = [b.block_id for b in blocks]
    # A few high-connectivity blocks mimic controllers, memory interfaces, or buses.
    hub_count = max(2, num_blocks // 8)
    hubs = list(rng.choice(block_ids, size=hub_count, replace=False))

    nets: List[Net] = []
    for j in range(num_nets):
        fanout = int(rng.choice([2, 2, 3, 3, 4, 5], p=[0.25, 0.25, 0.20, 0.15, 0.10, 0.05]))
        pins = set(rng.choice(block_ids, size=fanout, replace=False))
        if rng.random() < 0.45:
            pins.add(rng.choice(hubs))
        nets.append(Net(net_id=f"N{j:03d}", pins=tuple(sorted(pins))))

    return LayoutProblem(
        blocks=tuple(blocks),
        nets=tuple(nets),
        grid_width=grid_width,
        grid_height=grid_height,
    )


def problem_to_tables(problem: LayoutProblem) -> Tuple[List[Dict[str, object]], List[Dict[str, object]]]:
    """Convert a problem to simple tabular records for inspection or export."""
    block_rows = [b.__dict__ for b in problem.blocks]
    net_rows = [{"net_id": n.net_id, "pins": ";".join(n.pins)} for n in problem.nets]
    return block_rows, net_rows
