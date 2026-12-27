"""H7: delay-line bit-depth threshold as a function of array size N and
maximum steering angle, generalizing the single (N=16, 60 deg) operating
point V3 checked.

V3 found that, at N=16 steering to 60 deg, an 8-bit delay line makes
quantization-induced decoherence negligible next to H2's shared-trigger
jitter floor, while 4-6 bits are clearly insufficient. This module
derives the actual crossover -- the bit depth at which the quantization
phase-error std (beam_steering.py) equals the shared-trigger phase-error
std (jitter_budget_experiment.shared_trigger_skew_std_s) -- as a closed
form in (N, theta_max), and cross-checks it against a direct integer
search over beam_steering.py's own quantizer.

Derivation: quantizing the commanded-delay span
    span(N, theta) = (N - 1) * spacing_m * sin(theta) / c
with an n_bits uniform quantizer gives LSB = span / (2**n_bits - 1), and
quantization_phase_error_std_rad turns that into a phase-error std via
sigma_quant = 2*pi*f0*LSB/sqrt(12). Setting sigma_quant equal to the
shared-trigger sigma_shared(N) = 2*pi*f0*base_skew*sqrt(log2(N)) and
solving for n_bits (the 2*pi*f0 factors cancel):

    LSB_threshold = base_skew * sqrt(12 * log2(N))
    n_bits_threshold = log2(1 + span / LSB_threshold)

This is a continuous value; ceil(n_bits_threshold) is the smallest
integer bit depth at which quantization no longer dominates the
existing shared-trigger jitter floor.
"""
from __future__ import annotations

import math

from .beam_steering import (
    SPEED_OF_LIGHT_M_PER_S,
    quantization_phase_error_std_rad,
    quantize_delays_s,
    required_delays_s,
)


def threshold_bits_analytic(
    n_elements: int,
    spacing_m: float,
    theta_max_rad: float,
    base_skew_s: float,
    c: float = SPEED_OF_LIGHT_M_PER_S,
) -> float:
    """Continuous bit depth at which quantization sigma equals the
    shared-trigger sigma, from the closed-form derivation above. 0.0 for
    N<=1 or broadside (theta_max=0), where quantization has no effect
    (degenerate zero-span delay line) regardless of bit depth."""
    if n_elements <= 1:
        return 0.0
    span = (n_elements - 1) * spacing_m * abs(math.sin(theta_max_rad)) / c
    if span <= 0.0:
        return 0.0
    sigma_shared_time_s = base_skew_s * math.sqrt(math.log2(n_elements))
    if sigma_shared_time_s <= 0.0:
        return math.inf
    lsb_threshold_s = sigma_shared_time_s * math.sqrt(12.0)
    return math.log2(1.0 + span / lsb_threshold_s)


def threshold_bits_numeric(
    n_elements: int,
    spacing_m: float,
    f0_hz: float,
    theta_max_rad: float,
    sigma_shared_rad: float,
    c: float = SPEED_OF_LIGHT_M_PER_S,
    max_bits: int = 48,
) -> int:
    """Smallest integer n_bits for which beam_steering.py's own
    quantizer gives sigma_quant <= sigma_shared_rad, found by direct
    search over the actual quantizer (no reuse of the closed-form
    threshold above) -- the independent cross-check route."""
    commanded = required_delays_s(n_elements, spacing_m, theta_max_rad, c)
    if float(commanded.max()) - float(commanded.min()) <= 0.0:
        return 0
    for n_bits in range(1, max_bits + 1):
        _, lsb = quantize_delays_s(commanded, n_bits)
        sigma_quant = quantization_phase_error_std_rad(lsb, f0_hz)
        if sigma_quant <= sigma_shared_rad:
            return n_bits
    return max_bits + 1
