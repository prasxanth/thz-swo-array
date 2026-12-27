"""H9 experiment: confirm each H5 skew-scaling law's own closed-form
crossover condition (backlog item 9) against a direct numeric sweep,
at the same f0 operating point as H2/H4/H5, across a range of base
skews spanning well below to well above V2's own modeled 50 fs value.
"""
from __future__ import annotations

import math

import numpy as np

from .jitter_budget_experiment import F0_HZ
from .skew_law_crossover_conditions import (
    constant_law_has_crossover,
    find_crossover_index,
    linear_n_crossover_n_star,
    sweep_net_gain_generic,
)
from .skew_scaling_sensitivity import skew_constant, skew_linear_n

H9_BASE_SKEW_SWEEP_S = (1e-15, 1e-14, 5e-14, 1e-13, 1e-12, 1e-11)
H9_N_SWEEP = np.arange(1, 129)


def run_h9_linear_n_check() -> list[dict]:
    rows = []
    for base_skew in H9_BASE_SKEW_SWEEP_S:
        analytic_n_star = linear_n_crossover_n_star(F0_HZ, base_skew)
        gains = sweep_net_gain_generic(F0_HZ, base_skew, H9_N_SWEEP, skew_linear_n)
        idx = find_crossover_index(gains)
        numeric_n_at_crossover = float(H9_N_SWEEP[idx]) if idx is not None else None
        rows.append(dict(
            base_skew_s=base_skew, analytic_n_star=analytic_n_star,
            numeric_n_at_crossover=numeric_n_at_crossover,
        ))
    return rows


def run_h9_constant_check() -> list[dict]:
    rows = []
    for base_skew in H9_BASE_SKEW_SWEEP_S:
        analytic_says_crossover = constant_law_has_crossover(base_skew)
        gains = sweep_net_gain_generic(F0_HZ, base_skew, H9_N_SWEEP, skew_constant)
        idx = find_crossover_index(gains)
        rows.append(dict(
            base_skew_s=base_skew, analytic_says_crossover=analytic_says_crossover,
            numeric_found_crossover=idx is not None,
        ))
    return rows


def run() -> None:
    print(f"Operating point: f0={F0_HZ:.3e} Hz, N swept 1..{H9_N_SWEEP[-1]}")
    print()
    print("=== linear_n: analytic N*_crossover vs. numeric sweep (always exists) ===")
    print(f"{'base_skew(s)':>13} {'analytic N*':>12} {'numeric N at crossover':>23}")
    for row in run_h9_linear_n_check():
        print(f"{row['base_skew_s']:>13.3e} {row['analytic_n_star']:>12.2f} "
              f"{str(row['numeric_n_at_crossover']):>23}")

    print()
    print("=== constant: analytic says 'never' vs. numeric sweep ===")
    print(f"{'base_skew(s)':>13} {'analytic':>10} {'numeric found crossover':>24}")
    for row in run_h9_constant_check():
        analytic = "crossover" if row["analytic_says_crossover"] else "never"
        numeric = "yes" if row["numeric_found_crossover"] else "no"
        print(f"{row['base_skew_s']:>13.3e} {analytic:>10} {numeric:>24}")


if __name__ == "__main__":
    run()
