"""H5 experiment: how sensitive are V2's shared-trigger recovery-fraction
numbers to the assumed sqrt(log2(N)) skew-scaling law, versus two
alternative, physically plausible fan-out topologies?
"""
from __future__ import annotations

from .jitter_budget_experiment import F0_HZ
from .skew_scaling_sensitivity import (
    SCALING_LAWS,
    gain_and_recovery,
)

BASE_SKEW_S = 5.0e-14  # same value V2 modeled
N_VALUES = (1, 2, 4, 8, 16, 32, 64, 256, 1024)


def run_comparison() -> dict:
    results = {}
    for label, fn in SCALING_LAWS.items():
        rows = []
        for n in N_VALUES:
            gain, recovery = gain_and_recovery(n, F0_HZ, BASE_SKEW_S, fn)
            rows.append(dict(n=n, gain=gain, recovery=recovery))
        results[label] = rows
    return results


def run() -> None:
    print(f"Operating point: f0={F0_HZ:.3e} Hz, base skew={BASE_SKEW_S:.3e} s "
          f"(V2's modeled single-stage/fixed value)")
    print()
    results = run_comparison()
    for label, rows in results.items():
        print(f"=== {label} ===")
        print(f"{'N':>6} {'ideal':>8} {'gain':>10} {'recovery':>10}")
        for row in rows:
            print(f"{row['n']:>6} {float(row['n']):>8.1f} {row['gain']:>10.4f} "
                  f"{row['recovery']*100:>9.1f}%")
        print()


if __name__ == "__main__":
    run()
