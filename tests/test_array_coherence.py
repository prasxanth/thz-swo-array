"""Regression tests for array_coherence.py.

Validates the closed-form random-phase-error array gain formula against
a from-scratch Monte Carlo phasor sum (independent of the module's own
implementation), then checks the full time-domain gated-element
simulation converges to that same closed form in the narrowband,
small-jitter limit -- the cross-check this project's methodology
requires before trusting either route.
"""
import math
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from thzswo.array_coherence import (  # noqa: E402
    closed_form_coherent_gain,
    phase_error_from_timing_jitter,
    simulate_combined_power,
)


class TestArrayCoherence(unittest.TestCase):
    def test_zero_jitter_gives_ideal_coherent_gain_of_n(self):
        for n in (1, 4, 16, 64):
            self.assertAlmostEqual(closed_form_coherent_gain(n, 0.0), float(n), places=9)

    def test_large_jitter_gain_approaches_one(self):
        gain = closed_form_coherent_gain(64, phase_error_std_rad=50.0)
        self.assertAlmostEqual(gain, 1.0, places=2)

    def test_closed_form_matches_independent_monte_carlo_phasor_sum(self):
        rng = np.random.default_rng(12345)
        n, sigma = 16, 1.2
        n_trials = 400000
        phis = rng.normal(0.0, sigma, size=(n_trials, n))
        phasor_sum = np.sum(np.exp(1j * phis), axis=1)
        mc_gain = float(np.mean(np.abs(phasor_sum) ** 2)) / n
        closed = closed_form_coherent_gain(n, sigma)
        self.assertAlmostEqual(mc_gain, closed, delta=0.02 * closed)

    def test_phase_error_from_timing_jitter_scales_with_frequency(self):
        jitter = np.array([1e-12])
        phi_300ghz = phase_error_from_timing_jitter(jitter, 3.0e11)
        phi_30ghz = phase_error_from_timing_jitter(jitter, 3.0e10)
        self.assertAlmostEqual(phi_300ghz[0] / phi_30ghz[0], 10.0, places=6)

    def test_time_domain_simulation_converges_to_closed_form_narrowband_limit(self):
        # High Q (narrowband) and jitter small relative to the carrier
        # period: the full gated time-domain simulation should agree
        # with the pure-phasor closed form to within Monte Carlo noise.
        f0, q, gate = 1.0e11, 40.0, 3e-10
        n = 8
        rng = np.random.default_rng(7)
        for jitter_std_s in (0.0, 5e-13, 1.5e-12):
            sim_gain = simulate_combined_power(
                n, f0, q, gate, jitter_std_s, rng, n_trials=300
            )
            sigma_phi = phase_error_from_timing_jitter(np.array([jitter_std_s]), f0)[0]
            closed = closed_form_coherent_gain(n, sigma_phi)
            self.assertAlmostEqual(sim_gain, closed, delta=max(0.08 * closed, 0.3))

    def test_simulated_power_never_exceeds_ideal_coherent_bound(self):
        f0, q, gate = 1.0e11, 40.0, 3e-10
        n = 8
        rng = np.random.default_rng(3)
        gain = simulate_combined_power(n, f0, q, gate, 2e-12, rng, n_trials=300)
        self.assertLessEqual(gain, float(n) * 1.05)


if __name__ == "__main__":
    unittest.main()
