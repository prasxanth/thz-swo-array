"""H1/H2 experiment: does per-element switch timing jitter degrade an
SWO array's coherent combined power according to the standard
random-phase-error decoherence law (H1), and does a single-shared-
trigger architecture recover most of the gain that independently
triggered elements lose to that decoherence (H2)?

Operating point: f0 = 0.3 THz (one of Baum's named atmospheric
windows, THZM 2), Q = 15 (representative of the empirical Q range
Baum's planar SWO elements achieve, THZM 5-6), gate_duration set to
~2x the amplitude time constant at this (f0, Q) so each element
radiates most of its stored energy before the gate closes (consistent
with tva-antenna's own near-free-efficiency region).

Two trigger architectures are compared at each array size N:
- "independent": each element has its own switch/trigger timing
  jitter, modeled as i.i.d. Gaussian with std INDEPENDENT_JITTER_S --
  a representative order-of-magnitude value for a solid-state
  avalanche/photoconductive switch triggered by its own independent
  timing path (not fit to any specific measured device).
- "shared": a single trigger pulse is distributed to every element
  over a splitter/fan-out network; only small, geometry-driven
  path-length skew remains, modeled as i.i.d. Gaussian with std
  SHARED_BASE_SKEW_S at N=1 fan-out, growing as sqrt(log2(N)) with
  the number of splitter stages needed to reach N elements (each
  additional stage contributes a small independent skew term) --
  again a representative, not measured, scaling assumption, stated
  explicitly as a caveat.
"""
from __future__ import annotations

import math

import numpy as np

from .array_coherence import closed_form_coherent_gain, phase_error_from_timing_jitter, simulate_combined_power

F0_HZ = 3.0e11          # 0.30 THz atmospheric window (THZM 2)
Q = 15.0                # representative SWO element Q (THZM 5-6)
TAU_AMP_S = Q / (math.pi * F0_HZ)
GATE_DURATION_S = 2.0 * TAU_AMP_S

INDEPENDENT_JITTER_S = 2.0e-12   # 2 ps: representative independent switch jitter
SHARED_BASE_SKEW_S = 5.0e-14     # 50 fs: representative single-splitter-stage skew

N_VALUES = (1, 2, 4, 8, 16, 32, 64)

# Jitter-magnitude sweep for H1, at a fixed, representative array size,
# spanning well below one carrier period (3.33 ps at 0.3 THz) to several
# periods, to trace the decoherence law's actual shape rather than a
# single (possibly already-saturated) jitter value.
H1_N_FIXED = 16
H1_JITTER_SWEEP_S = (0.0, 5e-14, 1.5e-13, 5e-13, 1.0e-12, 2.0e-12, 4.0e-12)


def shared_trigger_skew_std_s(n_elements: int) -> float:
    """Residual timing skew std for a single-shared-trigger fan-out
    network reaching n_elements, growing as sqrt(number of splitter
    stages) under the stated independent-stage-skew assumption."""
    if n_elements <= 1:
        return 0.0
    stages = math.log2(n_elements)
    return SHARED_BASE_SKEW_S * math.sqrt(stages)


def run_h1_decoherence_law(rng: np.random.Generator) -> list[dict]:
    """H1: sweep jitter magnitude at a fixed, representative array size
    (H1_N_FIXED), comparing the closed-form decoherence law against the
    full time-domain gated-element simulation across a range spanning
    well below to several times one carrier period."""
    rows = []
    period_s = 1.0 / F0_HZ
    for jitter_s in H1_JITTER_SWEEP_S:
        sigma_phi = phase_error_from_timing_jitter(np.array([jitter_s]), F0_HZ)[0]
        closed = closed_form_coherent_gain(H1_N_FIXED, sigma_phi)
        sim = simulate_combined_power(
            H1_N_FIXED, F0_HZ, Q, GATE_DURATION_S, jitter_s, rng, n_trials=400
        )
        rows.append(dict(jitter_s=jitter_s, jitter_frac_of_period=jitter_s / period_s,
                          sigma_phi_rad=sigma_phi, ideal_gain=float(H1_N_FIXED),
                          closed_form_gain=closed, simulated_gain=sim))
    return rows


def run_h2_architecture_comparison(rng: np.random.Generator) -> list[dict]:
    """H2: at each N, compare ideal, independent-trigger, and
    shared-trigger coherent gain (closed-form), plus a time-domain
    simulation spot-check at two representative array sizes."""
    rows = []
    for n in N_VALUES:
        sigma_indep = phase_error_from_timing_jitter(np.array([INDEPENDENT_JITTER_S]), F0_HZ)[0]
        sigma_shared = phase_error_from_timing_jitter(
            np.array([shared_trigger_skew_std_s(n)]), F0_HZ
        )[0]
        gain_indep = closed_form_coherent_gain(n, sigma_indep)
        gain_shared = closed_form_coherent_gain(n, sigma_shared)
        row = dict(
            n=n,
            ideal_gain=float(n),
            independent_gain=gain_indep,
            shared_gain=gain_shared,
            shared_recovery_fraction=(gain_shared - 1.0) / (float(n) - 1.0) if n > 1 else 1.0,
            independent_recovery_fraction=(gain_indep - 1.0) / (float(n) - 1.0) if n > 1 else 1.0,
        )
        if n in (16, 64):
            row["sim_independent_gain"] = simulate_combined_power(
                n, F0_HZ, Q, GATE_DURATION_S, INDEPENDENT_JITTER_S, rng, n_trials=300
            )
            row["sim_shared_gain"] = simulate_combined_power(
                n, F0_HZ, Q, GATE_DURATION_S, shared_trigger_skew_std_s(n), rng, n_trials=300
            )
        rows.append(row)
    return rows


def run() -> None:
    rng = np.random.default_rng(2026)

    print(f"Operating point: f0={F0_HZ:.3e} Hz, Q={Q}, tau_amp={TAU_AMP_S:.3e} s, "
          f"gate={GATE_DURATION_S:.3e} s ({GATE_DURATION_S / (1.0 / F0_HZ):.1f} carrier cycles)")
    print(f"Independent-trigger jitter std: {INDEPENDENT_JITTER_S:.3e} s "
          f"({INDEPENDENT_JITTER_S / (1.0 / F0_HZ) * 360.0:.1f} deg carrier phase at 1 sigma)")
    print()

    print(f"=== H1: decoherence law vs. jitter magnitude, N={H1_N_FIXED} (period={1.0/F0_HZ:.3e} s) ===")
    print(f"{'jitter(s)':>12} {'frac of period':>15} {'sigma_phi(rad)':>15} "
          f"{'ideal':>7} {'closed-form':>13} {'simulated':>11}")
    for row in run_h1_decoherence_law(rng):
        print(f"{row['jitter_s']:>12.3e} {row['jitter_frac_of_period']:>15.4f} "
              f"{row['sigma_phi_rad']:>15.4f} {row['ideal_gain']:>7.1f} "
              f"{row['closed_form_gain']:>13.4f} {row['simulated_gain']:>11.4f}")

    print()
    print("=== H2: independent vs. shared-trigger architecture ===")
    print(f"{'N':>4} {'ideal':>8} {'indep gain':>11} {'shared gain':>12} "
          f"{'indep recov%':>13} {'shared recov%':>14}")
    for row in run_h2_architecture_comparison(rng):
        print(f"{row['n']:>4} {row['ideal_gain']:>8.1f} {row['independent_gain']:>11.4f} "
              f"{row['shared_gain']:>12.4f} {row['independent_recovery_fraction']*100:>12.1f}% "
              f"{row['shared_recovery_fraction']*100:>13.1f}%")
        if "sim_independent_gain" in row:
            print(f"      (time-domain sim check: independent={row['sim_independent_gain']:.4f}, "
                  f"shared={row['sim_shared_gain']:.4f})")


if __name__ == "__main__":
    run()
