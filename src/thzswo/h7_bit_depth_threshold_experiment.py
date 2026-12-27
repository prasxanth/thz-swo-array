"""H7 experiment: map the delay-line bit-depth threshold (backlog item 7)
as a function of array size N and max steering angle, generalizing V3's
single (N=16, 60 deg) operating point.

Same f0/spacing/base-skew operating point as H3 and H2 (jitter_budget_
experiment.py): f0 = 0.3 THz, spacing = lambda0/2, shared-trigger base
skew 50 fs with the sqrt(log2(N)) scaling law.
"""
from __future__ import annotations

import math

import numpy as np

from .array_coherence import phase_error_from_timing_jitter
from .beam_steering import SPEED_OF_LIGHT_M_PER_S
from .bit_depth_threshold import threshold_bits_analytic, threshold_bits_numeric
from .jitter_budget_experiment import F0_HZ, SHARED_BASE_SKEW_S, shared_trigger_skew_std_s

WAVELENGTH_M = SPEED_OF_LIGHT_M_PER_S / F0_HZ
SPACING_M = WAVELENGTH_M / 2.0

H7_N_SWEEP = (2, 4, 8, 16, 32, 64, 128, 256, 1024)
H7_ANGLE_SWEEP_DEG = (5.0, 15.0, 30.0, 45.0, 60.0, 75.0, 89.0)


def run_h7_threshold_grid() -> list[dict]:
    """For every (N, theta_max) pair, compute the analytic and the
    direct-search integer bit-depth threshold, and confirm they agree
    (ceil(analytic) == numeric)."""
    rows = []
    for n in H7_N_SWEEP:
        sigma_shared = phase_error_from_timing_jitter(
            np.array([shared_trigger_skew_std_s(n)]), F0_HZ
        )[0]
        for angle_deg in H7_ANGLE_SWEEP_DEG:
            theta = math.radians(angle_deg)
            analytic = threshold_bits_analytic(n, SPACING_M, theta, SHARED_BASE_SKEW_S)
            numeric = threshold_bits_numeric(n, SPACING_M, F0_HZ, theta, sigma_shared)
            rows.append(dict(
                n=n, angle_deg=angle_deg, sigma_shared_rad=sigma_shared,
                analytic_bits=analytic, numeric_bits=numeric,
                ceil_analytic_bits=math.ceil(analytic) if math.isfinite(analytic) else analytic,
            ))
    return rows


def run() -> None:
    print(f"Operating point: f0={F0_HZ:.3e} Hz, spacing={SPACING_M:.3e} m (lambda0/2), "
          f"base_skew={SHARED_BASE_SKEW_S:.3e} s")
    print()
    print(f"{'N':>5} {'angle(deg)':>10} {'sigma_shared(rad)':>18} "
          f"{'analytic bits':>14} {'ceil(analytic)':>15} {'numeric bits':>13} {'match':>6}")
    for row in run_h7_threshold_grid():
        match = "yes" if row["ceil_analytic_bits"] == row["numeric_bits"] else "NO"
        print(f"{row['n']:>5} {row['angle_deg']:>10.1f} {row['sigma_shared_rad']:>18.4f} "
              f"{row['analytic_bits']:>14.2f} {row['ceil_analytic_bits']:>15} "
              f"{row['numeric_bits']:>13} {match:>6}")


if __name__ == "__main__":
    run()
