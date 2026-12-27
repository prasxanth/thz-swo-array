"""Regression tests for H6 (switch-edge sensitivity), exercising
array_coherence.simulate_combined_power's existing edge_s parameter
rather than a new physics module."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from thzswo.array_coherence import simulate_combined_power
from thzswo.jitter_budget_experiment import (
    F0_HZ,
    GATE_DURATION_S,
    INDEPENDENT_JITTER_S,
    Q,
    shared_trigger_skew_std_s,
)

EDGE_FRACTIONS = (0.0, 0.1, 0.25, 0.5, 1.0)


class TestZeroJitterControl(unittest.TestCase):
    def test_zero_jitter_gain_is_exactly_n_regardless_of_edge(self):
        # At zero jitter, simulate_combined_power's jitter draw is
        # exactly zero (deterministic, no Monte Carlo noise) -- every
        # element fires in perfect sync regardless of its own envelope
        # shape, so a finite edge should not change the ideal gain of N.
        rng = np.random.default_rng(1)
        n = 16
        for edge_frac in EDGE_FRACTIONS:
            edge_s = edge_frac * GATE_DURATION_S
            gain = simulate_combined_power(n, F0_HZ, Q, GATE_DURATION_S, 0.0, rng,
                                            n_trials=5, edge_s=edge_s)
            self.assertAlmostEqual(gain, float(n), places=6)


class TestFiniteEdgeNeverExceedsIdealBound(unittest.TestCase):
    def test_gain_bounded_by_n_at_every_edge_and_jitter(self):
        rng = np.random.default_rng(2)
        n = 16
        for edge_frac in EDGE_FRACTIONS:
            edge_s = edge_frac * GATE_DURATION_S
            gain = simulate_combined_power(n, F0_HZ, Q, GATE_DURATION_S, 5.0e-13, rng,
                                            n_trials=100, edge_s=edge_s)
            self.assertLessEqual(gain, float(n) + 1e-6)
            self.assertGreaterEqual(gain, 0.0)


class TestEdgeDoesNotQualitativelyChangeDecoherence(unittest.TestCase):
    def test_gain_at_fixed_jitter_stays_within_a_narrow_band_across_edges(self):
        # H6's actual question: does switch rise time, independent of
        # jitter, materially change the decoherence conclusion? A
        # qualitative change would show gain moving far outside Monte
        # Carlo noise as edge grows; this checks it stays within a
        # generous but meaningful band (not the full [0, N] range).
        rng = np.random.default_rng(3)
        n = 16
        jitter_s = 5.0e-13
        gains = []
        for edge_frac in EDGE_FRACTIONS:
            edge_s = edge_frac * GATE_DURATION_S
            gains.append(simulate_combined_power(n, F0_HZ, Q, GATE_DURATION_S, jitter_s, rng,
                                                   n_trials=400, edge_s=edge_s))
        spread = max(gains) - min(gains)
        self.assertLess(spread, 0.3 * np.mean(gains))


class TestArchitectureComparisonSurvivesFiniteEdge(unittest.TestCase):
    def test_independent_trigger_still_recovers_almost_nothing_at_representative_edge(self):
        rng = np.random.default_rng(4)
        n = 16
        edge_s = 0.25 * GATE_DURATION_S
        gain = simulate_combined_power(n, F0_HZ, Q, GATE_DURATION_S, INDEPENDENT_JITTER_S, rng,
                                        n_trials=300, edge_s=edge_s)
        self.assertLess(gain, 2.0)

    def test_shared_trigger_still_recovers_most_of_ideal_gain_at_representative_edge(self):
        rng = np.random.default_rng(5)
        n = 16
        edge_s = 0.25 * GATE_DURATION_S
        gain = simulate_combined_power(n, F0_HZ, Q, GATE_DURATION_S, shared_trigger_skew_std_s(n), rng,
                                        n_trials=300, edge_s=edge_s)
        self.assertGreater(gain, 0.8 * n)


if __name__ == "__main__":
    unittest.main()
