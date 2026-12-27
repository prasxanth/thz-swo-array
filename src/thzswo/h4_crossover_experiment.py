"""H4 experiment: is there a crossover array size beyond which adding
more elements stops helping (or starts hurting) net coherent gain,
under V2's shared-trigger skew-scaling law (sigma_time(N) = base_skew *
sqrt(log2(N)))?

Runs the actual modeled base skew (50 fs, from jitter_budget_experiment.py)
out to a far larger N range than V2 checked (up to 2**40, vs. V2's 64),
and separately demonstrates the analytic threshold derived in
crossover_analysis.py by sweeping a hypothetical base skew chosen to sit
just below and just above it.
"""
from __future__ import annotations

import numpy as np

from .crossover_analysis import (
    crossover_base_skew_threshold_s,
    find_crossover_index,
    net_gain_power_law_exponent,
    sweep_net_gain,
)
from .jitter_budget_experiment import F0_HZ, SHARED_BASE_SKEW_S

N_POWERS = tuple(range(0, 41, 4))  # N = 2**0, 2**4, ..., 2**40
N_VALUES = np.array([2.0 ** k for k in N_POWERS])


def run_modeled_skew_sweep() -> list[dict]:
    gains = sweep_net_gain(F0_HZ, SHARED_BASE_SKEW_S, N_VALUES)
    idx = find_crossover_index(gains)
    return [dict(n=n, gain=g) for n, g in zip(N_VALUES, gains)], idx


def run_threshold_demo() -> dict:
    threshold = crossover_base_skew_threshold_s(F0_HZ)
    below = threshold * 0.5
    above = threshold * 2.0
    rows = {}
    for label, skew in (("below (0.5x threshold)", below), ("at threshold", threshold),
                        ("above (2x threshold)", above)):
        gains = sweep_net_gain(F0_HZ, skew, N_VALUES)
        idx = find_crossover_index(gains)
        exponent = net_gain_power_law_exponent(F0_HZ, skew)
        rows[label] = dict(base_skew_s=skew, exponent=exponent,
                            gains=list(zip(N_VALUES, gains)), crossover_idx=idx)
    return rows


def run() -> None:
    threshold = crossover_base_skew_threshold_s(F0_HZ)
    print(f"Operating point: f0={F0_HZ:.3e} Hz")
    print(f"Modeled (V2) single-stage base skew: {SHARED_BASE_SKEW_S:.3e} s")
    print(f"Analytic crossover threshold base skew: {threshold:.3e} s "
          f"({threshold / SHARED_BASE_SKEW_S:.1f}x the modeled value)")
    print()

    print("=== H4a: net coherent gain at the actual modeled base skew (50 fs), N up to 2**40 ===")
    rows, idx = run_modeled_skew_sweep()
    print(f"{'N':>15} {'gain':>18}")
    for row in rows:
        print(f"{row['n']:>15.3e} {row['gain']:>18.6e}")
    print(f"Crossover found in this range: {idx is not None} "
          f"(None means gain never decreased across the full sweep)")

    print()
    print("=== H4b: threshold demonstration (hypothetical base skew values) ===")
    demo = run_threshold_demo()
    for label, data in demo.items():
        print(f"\n-- {label}: base_skew={data['base_skew_s']:.3e} s, "
              f"power-law exponent={data['exponent']:.4f}, "
              f"crossover_idx={data['crossover_idx']} --")
        print(f"{'N':>15} {'gain':>18}")
        for n, g in data["gains"]:
            print(f"{n:>15.3e} {g:>18.6e}")


if __name__ == "__main__":
    run()
