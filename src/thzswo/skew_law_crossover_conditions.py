"""H9: V4 derived a closed-form crossover condition for V2's own
sqrt(log2(N)) shared-trigger skew-scaling law (K**2 vs ln(2), K =
2*pi*f0*base_skew). H5 introduced two alternative, physically
plausible fan-out skew-scaling laws (`skew_scaling_sensitivity.py`):
`skew_linear_n` (pessimistic, non-tree) and `skew_constant`
(optimistic, equal-length optical). This module works out each law's
OWN closed-form crossover condition, rather than just confirming H5's
qualitative finding (linear_n collapses fast, constant never
degrades).

Net coherent gain under any skew law sigma_time(N) is, from V1's
closed-form Ruze formula,

    gain(N) = 1 + (N - 1) * exp(-sigma_phi(N)**2),  sigma_phi(N) = K_law(N)

where K_law(N) = 2*pi*f0*sigma_time(N) is the carrier phase-error std
at array size N.

- `skew_constant`: sigma_time(N) = base_skew (N-independent for N>1),
  so sigma_phi(N) = K is a CONSTANT, independent of N. Then
  gain(N) = 1 + (N-1)*exp(-K**2) is linear in N with a strictly
  positive slope exp(-K**2) for any finite K -- monotonically
  increasing for every N, for every base_skew. There is NO interior
  maximum: a crossover NEVER exists under this law, for any base skew
  at all (not just the one tested in H5/V5).

- `skew_linear_n`: sigma_time(N) = base_skew*(N-1), so sigma_phi(N) =
  K*(N-1) GROWS with N, K = 2*pi*f0*base_skew. Writing x = N-1,
  gain = 1 + x*exp(-K**2 * x**2). d(gain)/dx = exp(-K**2*x**2) *
  (1 - 2*K**2*x**2), which is zero at x* = 1/(K*sqrt(2)) and changes
  sign from positive to negative there (a genuine interior maximum).
  So a crossover ALWAYS exists under this law, for ANY nonzero base
  skew, at
      N*_crossover = 1 + 1 / (K * sqrt(2))
                    = 1 + 1 / (2*sqrt(2)*pi*f0*base_skew).
  Unlike V4's sqrt(log2(N)) law, there is no threshold base skew
  separating "crossover" from "no crossover" cases -- the only
  question under linear_n is WHERE the crossover falls, not WHETHER
  it exists.
"""
from __future__ import annotations

import math

import numpy as np

from .array_coherence import closed_form_coherent_gain, phase_error_from_timing_jitter


def sweep_net_gain_generic(
    f0_hz: float, base_skew_s: float, n_values: np.ndarray, skew_fn
) -> np.ndarray:
    """Direct numeric route for ANY skew-scaling law skew_fn(n, base_skew)
    -> timing skew std -- the independent cross-check the closed-form
    conditions below are tested against."""
    gains = np.empty_like(n_values, dtype=float)
    for i, n in enumerate(n_values):
        sigma_time = skew_fn(n, base_skew_s)
        sigma_phi = phase_error_from_timing_jitter(np.array([sigma_time]), f0_hz)[0]
        gains[i] = closed_form_coherent_gain(n, sigma_phi)
    return gains


def find_crossover_index(gains: np.ndarray) -> int | None:
    """Same definition as crossover_analysis.py's own (duplicated here
    so this module has no circular import and stays independently
    readable): index of the first strict decrease, or None."""
    diffs = np.diff(gains)
    decreasing = np.where(diffs < 0.0)[0]
    return int(decreasing[0]) + 1 if decreasing.size > 0 else None


def constant_law_has_crossover(base_skew_s: float) -> bool:
    """Closed-form answer for `skew_constant`: NEVER, for any base
    skew (including base_skew == 0, the trivial no-decoherence case).
    gain(N) = 1 + (N-1)*exp(-K**2) is linear in N with strictly
    positive slope for every finite K, hence monotonically
    increasing for every N -- no interior maximum can exist."""
    return False


def linear_n_crossover_n_star(f0_hz: float, base_skew_s: float) -> float:
    """Closed-form crossover array size (continuous, not rounded to
    an integer N) for `skew_linear_n`: the N at which gain(N) is
    maximized, from the derivation above. math.inf for base_skew == 0
    (sigma stays zero at every N under this law too, so gain grows
    without bound and no finite maximum exists)."""
    if base_skew_s <= 0.0:
        return math.inf
    k = 2.0 * math.pi * f0_hz * base_skew_s
    return 1.0 + 1.0 / (k * math.sqrt(2.0))
