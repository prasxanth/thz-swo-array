"""H4: is there a crossover array size beyond which adding more elements,
under the shared-trigger architecture's own skew-scaling law (V2), stops
helping or starts hurting net coherent gain?

V2 modeled the shared-trigger fan-out network's residual skew as
growing with the number of splitter stages:

    sigma_time(N) = base_skew * sqrt(log2(N))

Plugging this into V1's closed-form Ruze gain formula gives a closed
form for net coherent gain as a function of N alone, which this module
solves analytically rather than just sweeping numerically.

Let K = 2*pi*f0*base_skew (the carrier phase-error std contributed by
one splitter stage). Then the phase-error variance at array size N is

    sigma_phi(N)**2 = K**2 * log2(N)

so the Ruze decay factor is

    exp(-sigma_phi(N)**2) = exp(-K**2 * log2(N)) = N ** (-K**2 / ln(2))

Net coherent gain is gain(N) = 1 + (N-1) * N**(-K**2/ln(2)), which for
large N behaves like N**(1 - K**2/ln(2)): a power law in N. That power
law's exponent, not just its coefficient, decides everything:

- If K**2 < ln(2) (equivalently base_skew < sqrt(ln(2))/(2*pi*f0)),
  the exponent is positive: net gain grows without bound as N grows
  (sublinearly, but with no interior maximum) -- there is NO crossover.
- If K**2 > ln(2), the exponent is negative: net gain eventually falls
  back toward 1 as N grows -- a genuine crossover array size exists.

This gives a single closed-form threshold on the base skew (equivalently
on f0, since K depends on both): `crossover_base_skew_threshold_s`.
`sweep_net_gain` and `find_crossover_index` provide the independent,
direct numeric route this threshold is cross-checked against (does an
actual finite-N sweep show a turning point exactly when, and only when,
the analytic condition predicts one?).
"""
from __future__ import annotations

import math

import numpy as np

from .array_coherence import closed_form_coherent_gain, phase_error_from_timing_jitter

LN2 = math.log(2.0)


def shared_trigger_skew_std_s_generic(n_elements: float, base_skew_s: float) -> float:
    """Same sqrt(number-of-splitter-stages) scaling law as V2's
    `shared_trigger_skew_std_s`, but with the single-stage base skew as
    an explicit argument, so the crossover condition can be tested
    against hypothetical base-skew values, not just the one modeled in
    `jitter_budget_experiment.py`."""
    if n_elements <= 1:
        return 0.0
    stages = math.log2(n_elements)
    return base_skew_s * math.sqrt(stages)


def crossover_base_skew_threshold_s(f0_hz: float) -> float:
    """The single-stage base skew above which a crossover array size
    exists under the sqrt(log2(N)) skew-scaling law (closed-form route):
    the base skew at which K**2 == ln(2), i.e. the net-gain power-law
    exponent (1 - K**2/ln(2)) crosses zero."""
    k_threshold = math.sqrt(LN2)
    return k_threshold / (2.0 * math.pi * f0_hz)


def net_gain_power_law_exponent(f0_hz: float, base_skew_s: float) -> float:
    """The large-N power-law exponent of net coherent gain, gain(N) ~
    N**exponent: positive means unbounded growth (no crossover),
    negative means gain eventually falls back toward 1 (crossover
    exists), zero is the boundary case."""
    k = 2.0 * math.pi * f0_hz * base_skew_s
    return 1.0 - (k ** 2) / LN2


def sweep_net_gain(f0_hz: float, base_skew_s: float, n_values: np.ndarray) -> np.ndarray:
    """Direct route: closed-form Ruze gain at each N in n_values, using
    the same skew-scaling law the analytic threshold above was derived
    from -- no shortcut through the power-law approximation."""
    gains = np.empty_like(n_values, dtype=float)
    for i, n in enumerate(n_values):
        sigma_time = shared_trigger_skew_std_s_generic(n, base_skew_s)
        sigma_phi = phase_error_from_timing_jitter(np.array([sigma_time]), f0_hz)[0]
        gains[i] = closed_form_coherent_gain(n, sigma_phi)
    return gains


def find_crossover_index(gains: np.ndarray) -> int | None:
    """Index of the first N in the swept sequence at which gain is
    strictly less than at the previous N (a genuine turning point), or
    None if gain is non-decreasing across the whole swept range."""
    diffs = np.diff(gains)
    decreasing = np.where(diffs < 0.0)[0]
    return int(decreasing[0]) + 1 if decreasing.size > 0 else None
