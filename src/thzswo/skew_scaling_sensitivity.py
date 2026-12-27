"""H5: how sensitive are V2's headline shared-trigger recovery-fraction
numbers to the sqrt(log2(N)) skew-scaling law V2 assumed for the
splitter/fan-out network's residual path-length skew?

V2's assumption (a binary-tree splitter, independent per-stage skew
terms combining in quadrature: sigma(N) = base*sqrt(log2(N))) is one
physically plausible topology, not the only one. This module adds two
alternatives spanning the range backlog item 5 named:

- `skew_linear_n`: skew grows linearly with the number of ELEMENTS
  (not splitter stages) -- a pessimistic stand-in for a fan-out
  topology that is not a balanced tree at all (e.g. a daisy-chained
  bus, where each additional element adds its own independent skew
  term in a simple, non-tree distribution path).
- `skew_constant`: skew does not grow with N at all -- an optimistic
  stand-in for an optical/photonic splitter built with equal-length-
  by-design waveguide paths, where the residual skew is a fixed
  fabrication-tolerance term independent of fan-out size.

`skew_sqrt_log2` reproduces V2's own assumption (duplicated here,
parametrized by base skew, rather than imported from
jitter_budget_experiment.py, so all three laws share one consistent
interface for the sensitivity sweep).
"""
from __future__ import annotations

import math

import numpy as np

from .array_coherence import closed_form_coherent_gain, phase_error_from_timing_jitter


def skew_sqrt_log2(n_elements: float, base_skew_s: float) -> float:
    """V2's own assumption: independent per-stage skew combining in
    quadrature across log2(N) splitter stages of a balanced tree."""
    if n_elements <= 1:
        return 0.0
    return base_skew_s * math.sqrt(math.log2(n_elements))


def skew_linear_n(n_elements: float, base_skew_s: float) -> float:
    """Pessimistic alternative: skew grows linearly with the number of
    elements, as for a non-tree (e.g. daisy-chained bus) distribution
    topology where each added element contributes its own independent
    skew term directly, not damped by log2(N) tree depth."""
    if n_elements <= 1:
        return 0.0
    return base_skew_s * (n_elements - 1.0)


def skew_constant(n_elements: float, base_skew_s: float) -> float:
    """Optimistic alternative: a fixed fabrication-tolerance skew,
    independent of N -- an equal-length-by-design optical/photonic
    splitter, where path lengths are matched by layout rather than by
    accumulating independent stage terms."""
    return 0.0 if n_elements <= 1 else base_skew_s


SCALING_LAWS = {
    "sqrt_log2 (V2's assumption)": skew_sqrt_log2,
    "linear_n (pessimistic, non-tree)": skew_linear_n,
    "constant (optimistic, optical)": skew_constant,
}


def recovery_fraction(n_elements: float, gain: float) -> float:
    """Fraction of the available gain-over-incoherent-summing actually
    recovered, V2's own metric: (gain - 1) / (ideal - 1)."""
    return 1.0 if n_elements <= 1 else (gain - 1.0) / (n_elements - 1.0)


def gain_and_recovery(n_elements: float, f0_hz: float, base_skew_s: float, skew_fn) -> tuple[float, float]:
    sigma_time = skew_fn(n_elements, base_skew_s)
    sigma_phi = phase_error_from_timing_jitter(np.array([sigma_time]), f0_hz)[0]
    gain = closed_form_coherent_gain(n_elements, sigma_phi)
    return gain, recovery_fraction(n_elements, gain)
