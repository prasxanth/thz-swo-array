"""H6 experiment: are V1's decoherence-law and V2's architecture-
comparison conclusions sensitive to switch rise time (a realistic,
non-instantaneous gate edge), independent of trigger timing jitter?

V1 and V2's time-domain simulation spot-checks both used an idealized,
instantaneous gate edge (edge_s=0 in `element_waveform`/
`simulate_combined_power`). A real switch cannot open or close in zero
time; `element_waveform`'s `edge_s` parameter already supports a
raised-cosine taper on the gate's closing edge (the same mechanism as
tva-antenna's own finite-switch-speed check, V4 there). This reruns
V1's jitter sweep and V2's architecture comparison with a swept,
nonzero edge time, to see whether a realistic switch changes either
conclusion.
"""
from __future__ import annotations

import math

import numpy as np

from .array_coherence import closed_form_coherent_gain, phase_error_from_timing_jitter, simulate_combined_power
from .jitter_budget_experiment import (
    F0_HZ,
    GATE_DURATION_S,
    INDEPENDENT_JITTER_S,
    Q,
    shared_trigger_skew_std_s,
)

# Edge time as a fraction of the gate duration, spanning tva-antenna's
# own V4 range: 0 (ideal/instantaneous) up to 1.0 (the taper spans the
# whole gate, no sharp cutoff left at all).
EDGE_FRACTIONS = (0.0, 0.1, 0.25, 0.5, 1.0)

H6A_N_FIXED = 16
H6A_JITTER_S = 5.0e-13  # 0.5 ps: V1's "half gain" region, the most sensitive point to perturb

H6B_N_VALUES = (16, 64)
H6B_EDGE_FRACTION = 0.25  # a representative, moderate switch rise time


def run_h6a_edge_sweep_at_fixed_jitter(rng: np.random.Generator) -> list[dict]:
    """H6a: at a fixed, representative array size and jitter value, sweep
    switch edge time and compare simulated gain to the ideal-edge
    baseline."""
    rows = []
    for edge_frac in EDGE_FRACTIONS:
        edge_s = edge_frac * GATE_DURATION_S
        gain = simulate_combined_power(
            H6A_N_FIXED, F0_HZ, Q, GATE_DURATION_S, H6A_JITTER_S, rng,
            n_trials=400, edge_s=edge_s,
        )
        rows.append(dict(edge_frac=edge_frac, edge_s=edge_s, gain=gain))
    return rows


def run_h6a_zero_jitter_control(rng: np.random.Generator) -> list[dict]:
    """Control: at zero jitter, every element fires in perfect sync, so
    a finite edge (which only reshapes each element's own envelope, not
    their relative phase) should not change the ideal gain of N."""
    rows = []
    for edge_frac in EDGE_FRACTIONS:
        edge_s = edge_frac * GATE_DURATION_S
        gain = simulate_combined_power(
            H6A_N_FIXED, F0_HZ, Q, GATE_DURATION_S, 0.0, rng, n_trials=50, edge_s=edge_s,
        )
        rows.append(dict(edge_frac=edge_frac, edge_s=edge_s, gain=gain))
    return rows


def run_h6b_architecture_comparison(rng: np.random.Generator) -> list[dict]:
    """H6b: rerun V2's independent-vs-shared architecture comparison at
    a representative nonzero edge time, at two array sizes."""
    edge_s = H6B_EDGE_FRACTION * GATE_DURATION_S
    rows = []
    for n in H6B_N_VALUES:
        sim_indep_ideal = simulate_combined_power(
            n, F0_HZ, Q, GATE_DURATION_S, INDEPENDENT_JITTER_S, rng, n_trials=300, edge_s=0.0,
        )
        sim_indep_edge = simulate_combined_power(
            n, F0_HZ, Q, GATE_DURATION_S, INDEPENDENT_JITTER_S, rng, n_trials=300, edge_s=edge_s,
        )
        sim_shared_ideal = simulate_combined_power(
            n, F0_HZ, Q, GATE_DURATION_S, shared_trigger_skew_std_s(n), rng, n_trials=300, edge_s=0.0,
        )
        sim_shared_edge = simulate_combined_power(
            n, F0_HZ, Q, GATE_DURATION_S, shared_trigger_skew_std_s(n), rng, n_trials=300, edge_s=edge_s,
        )
        rows.append(dict(n=n, sim_indep_ideal=sim_indep_ideal, sim_indep_edge=sim_indep_edge,
                          sim_shared_ideal=sim_shared_ideal, sim_shared_edge=sim_shared_edge))
    return rows


def run() -> None:
    rng = np.random.default_rng(2026)

    print(f"Operating point: f0={F0_HZ:.3e} Hz, Q={Q}, gate={GATE_DURATION_S:.3e} s")
    print()

    print(f"=== H6a: zero-jitter control, N={H6A_N_FIXED} (should stay ~ideal at every edge) ===")
    print(f"{'edge/gate':>10} {'edge(s)':>12} {'gain':>8}")
    for row in run_h6a_zero_jitter_control(rng):
        print(f"{row['edge_frac']:>10.2f} {row['edge_s']:>12.3e} {row['gain']:>8.4f}")

    print()
    print(f"=== H6a: edge sweep at fixed jitter={H6A_JITTER_S:.3e} s, N={H6A_N_FIXED} ===")
    print(f"{'edge/gate':>10} {'edge(s)':>12} {'gain':>8}")
    for row in run_h6a_edge_sweep_at_fixed_jitter(rng):
        print(f"{row['edge_frac']:>10.2f} {row['edge_s']:>12.3e} {row['gain']:>8.4f}")

    print()
    print(f"=== H6b: architecture comparison at edge/gate={H6B_EDGE_FRACTION} ===")
    print(f"{'N':>4} {'indep ideal':>12} {'indep edge':>11} {'shared ideal':>13} {'shared edge':>12}")
    for row in run_h6b_architecture_comparison(rng):
        print(f"{row['n']:>4} {row['sim_indep_ideal']:>12.4f} {row['sim_indep_edge']:>11.4f} "
              f"{row['sim_shared_ideal']:>13.4f} {row['sim_shared_edge']:>12.4f}")


if __name__ == "__main__":
    run()
