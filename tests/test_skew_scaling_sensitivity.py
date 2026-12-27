"""Regression tests for src/thzswo/skew_scaling_sensitivity.py (H5)."""
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from thzswo.skew_scaling_sensitivity import (
    gain_and_recovery,
    skew_constant,
    skew_linear_n,
    skew_sqrt_log2,
)

F0_HZ = 3.0e11
BASE_SKEW_S = 5.0e-14  # the actual value V2 modeled


class TestScalingLawsAgreeAtTheirCommonPoints(unittest.TestCase):
    def test_all_laws_give_zero_skew_at_n_equals_one(self):
        for fn in (skew_sqrt_log2, skew_linear_n, skew_constant):
            self.assertEqual(fn(1, BASE_SKEW_S), 0.0)

    def test_all_laws_give_base_skew_at_n_equals_two(self):
        # log2(2)=1 so sqrt_log2 gives base*1; linear_n gives base*(2-1)=base;
        # constant gives base by definition -- all three coincide at N=2.
        for fn in (skew_sqrt_log2, skew_linear_n, skew_constant):
            self.assertAlmostEqual(fn(2, BASE_SKEW_S), BASE_SKEW_S, places=20)


class TestReproducesV2(unittest.TestCase):
    def test_sqrt_log2_matches_v2_recovery_fraction_at_n16(self):
        _, recovery = gain_and_recovery(16, F0_HZ, BASE_SKEW_S, skew_sqrt_log2)
        self.assertAlmostEqual(recovery, 0.965, places=2)

    def test_sqrt_log2_matches_v2_recovery_fraction_at_n64(self):
        _, recovery = gain_and_recovery(64, F0_HZ, BASE_SKEW_S, skew_sqrt_log2)
        self.assertAlmostEqual(recovery, 0.948, places=2)


class TestScalingLawOrdering(unittest.TestCase):
    def test_constant_skew_grows_least_recovery_fraction_most_of_the_three(self):
        for n in (8, 16, 64, 256):
            _, r_sqrt = gain_and_recovery(n, F0_HZ, BASE_SKEW_S, skew_sqrt_log2)
            _, r_linear = gain_and_recovery(n, F0_HZ, BASE_SKEW_S, skew_linear_n)
            _, r_const = gain_and_recovery(n, F0_HZ, BASE_SKEW_S, skew_constant)
            self.assertGreaterEqual(r_const, r_sqrt)
            self.assertGreaterEqual(r_sqrt, r_linear)

    def test_constant_skew_recovery_fraction_is_independent_of_n(self):
        recoveries = [gain_and_recovery(n, F0_HZ, BASE_SKEW_S, skew_constant)[1]
                      for n in (2, 4, 16, 64, 1024)]
        for r in recoveries[1:]:
            self.assertAlmostEqual(r, recoveries[0], places=9)

    def test_linear_n_recovery_fraction_collapses_to_near_zero_by_modest_n(self):
        _, recovery_at_64 = gain_and_recovery(64, F0_HZ, BASE_SKEW_S, skew_linear_n)
        self.assertLess(recovery_at_64, 0.01)

    def test_sqrt_log2_recovery_fraction_declines_slowly_with_n(self):
        _, r16 = gain_and_recovery(16, F0_HZ, BASE_SKEW_S, skew_sqrt_log2)
        _, r64 = gain_and_recovery(64, F0_HZ, BASE_SKEW_S, skew_sqrt_log2)
        self.assertLess(r64, r16)
        self.assertGreater(r64, 0.9)


if __name__ == "__main__":
    unittest.main()
