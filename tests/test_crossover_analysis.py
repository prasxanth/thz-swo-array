"""Regression tests for src/thzswo/crossover_analysis.py (H4)."""
import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from thzswo.crossover_analysis import (
    crossover_base_skew_threshold_s,
    find_crossover_index,
    net_gain_power_law_exponent,
    sweep_net_gain,
)

F0_HZ = 3.0e11
N_VALUES = np.array([2.0 ** k for k in range(0, 41)])  # up to 2**40 elements


class TestAnalyticThreshold(unittest.TestCase):
    def test_exponent_is_zero_exactly_at_threshold(self):
        threshold = crossover_base_skew_threshold_s(F0_HZ)
        exponent = net_gain_power_law_exponent(F0_HZ, threshold)
        self.assertAlmostEqual(exponent, 0.0, places=9)

    def test_exponent_positive_below_threshold_negative_above(self):
        threshold = crossover_base_skew_threshold_s(F0_HZ)
        below = net_gain_power_law_exponent(F0_HZ, threshold * 0.5)
        above = net_gain_power_law_exponent(F0_HZ, threshold * 2.0)
        self.assertGreater(below, 0.0)
        self.assertLess(above, 0.0)

    def test_threshold_scales_inversely_with_frequency(self):
        low_f0_threshold = crossover_base_skew_threshold_s(1.0e11)
        high_f0_threshold = crossover_base_skew_threshold_s(1.0e12)
        self.assertAlmostEqual(low_f0_threshold, high_f0_threshold * 10.0, places=20)


class TestDirectSweepCrossChecksAnalyticThreshold(unittest.TestCase):
    def test_no_crossover_in_sweep_below_threshold(self):
        threshold = crossover_base_skew_threshold_s(F0_HZ)
        gains = sweep_net_gain(F0_HZ, threshold * 0.5, N_VALUES)
        self.assertIsNone(find_crossover_index(gains))
        self.assertGreater(gains[-1], gains[len(gains) // 2])

    def test_crossover_appears_in_sweep_above_threshold(self):
        threshold = crossover_base_skew_threshold_s(F0_HZ)
        gains = sweep_net_gain(F0_HZ, threshold * 2.0, N_VALUES)
        idx = find_crossover_index(gains)
        self.assertIsNotNone(idx)
        self.assertGreater(idx, 0)

    def test_actual_modeled_base_skew_is_well_below_threshold(self):
        # The 50 fs value V2 actually used in jitter_budget_experiment.py.
        modeled_base_skew_s = 5.0e-14
        threshold = crossover_base_skew_threshold_s(F0_HZ)
        self.assertLess(modeled_base_skew_s, threshold)
        gains = sweep_net_gain(F0_HZ, modeled_base_skew_s, N_VALUES)
        self.assertIsNone(find_crossover_index(gains))

    def test_gain_at_threshold_grows_much_more_slowly_than_below_it(self):
        threshold = crossover_base_skew_threshold_s(F0_HZ)
        gains_below = sweep_net_gain(F0_HZ, threshold * 0.1, N_VALUES)
        gains_at = sweep_net_gain(F0_HZ, threshold, N_VALUES)
        growth_below = gains_below[-1] / gains_below[len(gains_below) // 2]
        growth_at = gains_at[-1] / gains_at[len(gains_at) // 2]
        self.assertLess(growth_at, growth_below)


if __name__ == "__main__":
    unittest.main()
