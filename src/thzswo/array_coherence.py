"""Coherent combining of N switched-oscillator elements under per-element
switch timing jitter.

Core physics question (H1 in HYPOTHESES.md): if each element fires at
its own trigger time t_i = jitter_i (a random timing error relative to
the array's nominal common fire time), how much does the array's
combined radiated power fall short of the ideal, perfectly-coherent
N**2 scaling?

A timing error dt at carrier frequency f0 is, to the carrier, a phase
error phi = 2*pi*f0*dt (mod 2*pi) -- this is what makes switch jitter
such an unforgiving constraint at THz frequencies specifically: a
0.3 THz carrier has a 3.33 ps period, so a jitter of a few hundred
femtoseconds is already a significant fraction of a full cycle.

Two independent routes to the same quantity are implemented and
cross-checked (see tests/test_array_coherence.py):
1. `closed_form_coherent_gain`: the standard random-phase-error array
   gain-loss formula (a Ruze-type result), derived from pure complex
   phasors -- the textbook benchmark this module is validated against.
2. `simulate_combined_power`: a full time-domain simulation of N gated
   decaying-sinusoid elements (swo_element.py), each with its own
   timing jitter, summed on a shared time grid and peak-power-measured
   -- the more physically complete model, which should reduce to (1)
   in the narrowband (Q >> 1, jitter << gate duration) limit.
"""
from __future__ import annotations

import math

import numpy as np

from .swo_element import element_waveform


def phase_error_from_timing_jitter(jitter_s: np.ndarray, f0_hz: float) -> np.ndarray:
    """Carrier phase error (radians) induced by a timing jitter at f0_hz."""
    return 2.0 * math.pi * f0_hz * jitter_s


def closed_form_coherent_gain(n_elements: int, phase_error_std_rad: float) -> float:
    """Expected combined power, N independent unit-amplitude phasors with
    i.i.d. random phase error ~ N(0, phase_error_std_rad), relative to
    one element's own power (so the ideal, zero-jitter value is N**2 / N = N,
    i.e. this returns "gain over a single element", which is N at sigma=0
    and falls toward 1 as sigma -> infinity).

    Standard result: for phasors exp(j*phi_i), phi_i i.i.d. N(0, sigma^2),
    E[|sum_i exp(j*phi_i)|**2] = N + N*(N-1)*|E[exp(j*phi)]|**2
                                 = N + N*(N-1)*exp(-sigma^2)
    (using E[exp(j*phi)] = exp(-sigma^2/2) for a zero-mean Gaussian phi,
    the standard characteristic-function result). Dividing by N (one
    element's own power = 1) gives the per-element-normalized gain below.
    """
    sigma2 = phase_error_std_rad ** 2
    expected_power = n_elements + n_elements * (n_elements - 1) * math.exp(-sigma2)
    return expected_power / n_elements


def simulate_combined_power(
    n_elements: int,
    f0_hz: float,
    q: float,
    gate_duration_s: float,
    jitter_std_s: float,
    rng: np.random.Generator,
    n_trials: int = 200,
    edge_s: float = 0.0,
    oversample_cycles: float = 40.0,
) -> float:
    """Monte Carlo estimate of E[peak combined power] / (N * peak single-element power),
    for N gated elements with i.i.d. Gaussian timing jitter (std jitter_std_s),
    averaged over n_trials independent jitter draws. Normalized the same
    way as `closed_form_coherent_gain` (coherent gain relative to
    incoherent summing of N independent unit-power elements): N at zero
    jitter, falling toward 1 as jitter grows.

    The time grid spans enough cycles before/after nominal fire time to
    hold the full gated decay plus several jitter standard deviations,
    sampled finely enough (oversample_cycles periods per cycle) to resolve
    the carrier without aliasing the peak.
    """
    tau_amp = q / (math.pi * f0_hz)
    period = 1.0 / f0_hz
    t_span = max(gate_duration_s, tau_amp) * 3.0 + 6.0 * jitter_std_s + period
    sample_rate = f0_hz * oversample_cycles
    n_samples = int(round(t_span * sample_rate)) * 2
    t = np.linspace(-t_span, t_span, n_samples)

    single = element_waveform(t, f0_hz, q, gate_duration_s, start_time_s=0.0, edge_s=edge_s)
    single_peak_power = float(np.max(single ** 2))

    combined_peaks = np.empty(n_trials)
    for trial in range(n_trials):
        jitters = rng.normal(0.0, jitter_std_s, size=n_elements) if jitter_std_s > 0.0 else np.zeros(n_elements)
        total = np.zeros_like(t)
        for dt in jitters:
            total += element_waveform(t, f0_hz, q, gate_duration_s, start_time_s=dt, edge_s=edge_s)
        combined_peaks[trial] = np.max(total ** 2)

    return float(np.mean(combined_peaks)) / (n_elements * single_peak_power)
