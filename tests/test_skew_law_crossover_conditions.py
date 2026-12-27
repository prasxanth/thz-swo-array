import math

import numpy as np
import pytest

from thzswo.jitter_budget_experiment import F0_HZ
from thzswo.skew_law_crossover_conditions import (
    constant_law_has_crossover,
    find_crossover_index,
    linear_n_crossover_n_star,
    sweep_net_gain_generic,
)
from thzswo.skew_scaling_sensitivity import skew_constant, skew_linear_n

N_SWEEP = np.arange(1, 129)


def test_linear_n_crossover_n_star_is_finite_positive_for_any_base_skew():
    for base_skew in (1e-15, 1e-14, 5e-14, 1e-12, 1e-10):
        n_star = linear_n_crossover_n_star(F0_HZ, base_skew)
        assert math.isfinite(n_star)
        assert n_star > 1.0


def test_linear_n_crossover_n_star_is_infinite_at_zero_base_skew():
    assert linear_n_crossover_n_star(F0_HZ, 0.0) == math.inf


@pytest.mark.parametrize("base_skew", (1e-14, 5e-14, 1e-13, 1e-12))
def test_linear_n_numeric_discrete_argmax_matches_analytic(base_skew):
    """The discrete sweep's argmax (one step before the first detected
    decrease) should sit within 1 array index of the continuous
    analytic maximum -- the expected discretization gap, not a
    disagreement between the two routes."""
    analytic_n_star = linear_n_crossover_n_star(F0_HZ, base_skew)
    gains = sweep_net_gain_generic(F0_HZ, base_skew, N_SWEEP, skew_linear_n)
    idx = find_crossover_index(gains)
    assert idx is not None
    discrete_argmax_n = float(N_SWEEP[idx - 1])
    assert abs(discrete_argmax_n - analytic_n_star) < 1.5


def test_linear_n_v5_operating_point_crossover_well_inside_v5_checked_range():
    """V5 found linear_n collapses to zero recovery by N=32 at the
    project's own 50 fs base skew. The closed-form crossover (the
    gain's interior maximum) should fall well before that, consistent
    with "already crossed over" by N=32."""
    n_star = linear_n_crossover_n_star(F0_HZ, 5.0e-14)
    assert 1.0 < n_star < 32.0


def test_constant_law_never_crosses_over_analytically():
    for base_skew in (1e-15, 1e-14, 5e-14, 1e-12, 1e-10, 1e-8):
        assert constant_law_has_crossover(base_skew) is False


@pytest.mark.parametrize("base_skew", (1e-15, 1e-14, 5e-14, 1e-13, 1e-12))
def test_constant_law_numeric_sweep_never_finds_a_crossover(base_skew):
    gains = sweep_net_gain_generic(F0_HZ, base_skew, N_SWEEP, skew_constant)
    assert find_crossover_index(gains) is None
    assert np.all(np.diff(gains) >= -1e-12)
