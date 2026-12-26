"""Single switched-oscillator (SWO) radiating element.

Physical picture, identical to the mechanism already built and
validated in `../tva-antenna/src/tva/gated_resonator.py`: a
high-Q resonant circuit (L, C set the center frequency f0; the
combination of radiation and loss resistance sets Q) is charged,
then connected to its radiating load, and its energy is released
either as a natural ring-down or cut short ("gated") by a fast
switch. The same physics applies whether the resonator is an RF/HF
RLC circuit (as in tva-antenna) or a planar THz switched oscillator
of the kind Baum describes in SSN 532/539/THZM 5-6, where empirical
design laws relate Q and f0 to substrate height and switch geometry
instead of to explicit L/C values -- this module treats (f0, Q) as
the given operating point either way, not re-deriving the THz-specific
Q/f0 design laws themselves.

This module is reused, not re-derived: the amplitude-decay and
gating formulas are the exact closed forms validated in
tva-antenna's own test suite. It adds only a per-element start-time
offset, the mechanism this project's own array-coherence question
needs.
"""
from __future__ import annotations

import math

import numpy as np

EPS0 = 8.8541878128e-12
MU0 = 4e-7 * np.pi
C0 = 1.0 / math.sqrt(EPS0 * MU0)


def amplitude_time_constant(f0_hz: float, q: float) -> float:
    """tau_amp: envelope amplitude decay time constant of a resonator at (f0, Q).

    Identical closed form to tva-antenna's gated_resonator.py.
    """
    return q / (math.pi * f0_hz)


def radiated_energy_fraction(gate_duration_s: float, tau_amp_s: float) -> float:
    """Fraction of a shot's stored energy radiated before the gate closes.

    Identical closed form to tva-antenna's gated_resonator.py.
    """
    return 1.0 - math.exp(-2.0 * gate_duration_s / tau_amp_s)


def element_waveform(
    t: np.ndarray,
    f0_hz: float,
    q: float,
    gate_duration_s: float,
    start_time_s: float = 0.0,
    edge_s: float = 0.0,
) -> np.ndarray:
    """Radiated waveform of one gated element, evaluated on a shared time grid `t`.

    `start_time_s` is this element's trigger time (its timing-jitter
    offset relative to the array's nominal, common fire time t=0).
    Before start_time_s the element has not fired and radiates
    nothing; after that, it follows the same gated decay as
    tva-antenna's simulate_gated_decay, in its own local time
    tau = t - start_time_s.
    """
    tau_amp = amplitude_time_constant(f0_hz, q)
    local_t = t - start_time_s
    envelope = np.exp(-np.clip(local_t, 0.0, None) / tau_amp)
    carrier = np.cos(2.0 * math.pi * f0_hz * local_t)
    fired = (local_t >= 0.0).astype(float)

    if edge_s <= 0.0:
        gate = (local_t <= gate_duration_s).astype(float)
    else:
        gate = np.ones_like(local_t)
        edge_start = gate_duration_s - edge_s
        in_edge = (local_t > edge_start) & (local_t <= gate_duration_s)
        gate[in_edge] = 0.5 * (1.0 + np.cos(math.pi * (local_t[in_edge] - edge_start) / edge_s))
        gate[local_t > gate_duration_s] = 0.0

    return fired * envelope * carrier * gate
