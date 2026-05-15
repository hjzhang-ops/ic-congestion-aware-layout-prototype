from src.data_generator import generate_synthetic_problem
from src.preprocessing import random_legal_placement
from src.evaluation import evaluate_layout, overlap_area
from src.baseline import random_wirelength_baseline
from src.model import CongestionAwareAnnealer
import numpy as np


def test_generator_shapes():
    problem = generate_synthetic_problem(num_blocks=8, num_nets=10, seed=1)
    assert len(problem.blocks) == 8
    assert len(problem.nets) == 10
    assert problem.grid_width > 0


def test_random_placement_is_legal():
    problem = generate_synthetic_problem(num_blocks=8, num_nets=10, seed=2)
    placement = random_legal_placement(problem, np.random.default_rng(2))
    assert set(placement.keys()) == {b.block_id for b in problem.blocks}
    assert overlap_area(problem, placement) == 0


def test_evaluation_has_expected_metrics():
    problem = generate_synthetic_problem(num_blocks=8, num_nets=10, seed=3)
    placement = random_wirelength_baseline(problem, trials=5, seed=3)
    metrics = evaluate_layout(problem, placement)
    assert "wirelength" in metrics
    assert "congestion" in metrics
    assert metrics["wirelength"] >= 0


def test_annealer_runs_small_instance():
    problem = generate_synthetic_problem(num_blocks=8, num_nets=10, seed=4)
    baseline = random_wirelength_baseline(problem, trials=5, seed=4)
    annealer = CongestionAwareAnnealer(problem, seed=5, iterations=10)
    improved, diagnostics = annealer.fit(initial=baseline)
    assert set(improved.keys()) == {b.block_id for b in problem.blocks}
    assert diagnostics["iterations"] == 10
