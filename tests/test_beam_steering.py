"""Regression tests for src/thzswo/beam_steering.py (H3)."""
import math
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from thzswo.beam_steering import (
    SPEED_OF_LIGHT_M_PER_S,
    array_factor_gain,
    direct_quantized_gain,
    predicted_gain_from_quantization,
    quantize_delays_s,
    quantization_phase_error_std_rad,
    required_delays_s,
)

F0_HZ = 3.0e11
WAVELENGTH_M = SPEED_OF_LIGHT_M_PER_S / F0_HZ
SPACING_M = WAVELENGTH_M / 2.0


class TestArrayFactorSteering(unittest.TestCase):
    def test_perfect_steering_gives_ideal_coherent_gain_of_n(self):
        for n in (2, 8, 16):
            for angle_deg in (0.0, 15.0, 30.0, 45.0):
                steer = math.radians(angle_deg)
                gain = array_factor_gain(n, SPACING_M, F0_HZ, steer, steer)
                self.assertAlmostEqual(gain, float(n), places=6)

    def test_looking_off_the_steered_direction_gives_less_than_ideal_gain(self):
        steer = math.radians(30.0)
        off_look = math.radians(45.0)
        ideal = array_factor_gain(16, SPACING_M, F0_HZ, steer, steer)
        off = array_factor_gain(16, SPACING_M, F0_HZ, steer, off_look)
        self.assertLess(off, ideal)

    def test_broadside_requires_zero_delay(self):
        delays = required_delays_s(16, SPACING_M, 0.0)
        np.testing.assert_allclose(delays, 0.0, atol=1e-30)

    def test_required_delay_grows_with_angle_and_element_index(self):
        small = required_delays_s(16, SPACING_M, math.radians(10.0))
        large = required_delays_s(16, SPACING_M, math.radians(50.0))
        self.assertTrue(np.all(large[1:] > small[1:]))
        self.assertTrue(np.all(np.diff(small) >= 0.0))


class TestQuantization(unittest.TestCase):
    def test_broadside_steering_has_zero_quantization_lsb(self):
        delays = required_delays_s(16, SPACING_M, 0.0)
        _, lsb = quantize_delays_s(delays, n_bits=8)
        self.assertEqual(lsb, 0.0)

    def test_lsb_grows_with_steering_angle(self):
        lsbs = []
        for angle_deg in (5.0, 20.0, 40.0, 60.0):
            delays = required_delays_s(16, SPACING_M, math.radians(angle_deg))
            _, lsb = quantize_delays_s(delays, n_bits=8)
            lsbs.append(lsb)
        self.assertTrue(all(b > a for a, b in zip(lsbs, lsbs[1:])))

    def test_lsb_grows_with_array_size_at_fixed_angle(self):
        steer = math.radians(30.0)
        lsbs = []
        for n in (4, 16, 64):
            delays = required_delays_s(n, SPACING_M, steer)
            _, lsb = quantize_delays_s(delays, n_bits=8)
            lsbs.append(lsb)
        self.assertTrue(all(b > a for a, b in zip(lsbs, lsbs[1:])))

    def test_more_bits_shrinks_lsb(self):
        delays = required_delays_s(16, SPACING_M, math.radians(30.0))
        _, lsb_coarse = quantize_delays_s(delays, n_bits=4)
        _, lsb_fine = quantize_delays_s(delays, n_bits=10)
        self.assertLess(lsb_fine, lsb_coarse)

    def test_phase_error_std_scales_with_frequency(self):
        low = quantization_phase_error_std_rad(1e-13, 1.0e11)
        high = quantization_phase_error_std_rad(1e-13, 1.0e12)
        self.assertAlmostEqual(high, low * 10.0, places=9)


class TestSteeringCoherenceInteraction(unittest.TestCase):
    def test_predicted_gain_falls_as_steering_angle_grows(self):
        gains = []
        for angle_deg in (1.0, 15.0, 30.0, 45.0, 60.0):
            steer = math.radians(angle_deg)
            gains.append(predicted_gain_from_quantization(16, SPACING_M, F0_HZ, steer, n_bits=6))
        self.assertTrue(all(a >= b for a, b in zip(gains, gains[1:])))

    def test_adding_extra_jitter_never_increases_predicted_gain(self):
        steer = math.radians(30.0)
        no_extra = predicted_gain_from_quantization(16, SPACING_M, F0_HZ, steer, n_bits=8)
        with_extra = predicted_gain_from_quantization(
            16, SPACING_M, F0_HZ, steer, n_bits=8, extra_phase_error_std_rad=0.5
        )
        self.assertLessEqual(with_extra, no_extra)

    def test_direct_and_predicted_quantized_gain_agree_on_average(self):
        # The direct route is deterministic per angle (a quantization
        # "fringe" pattern); average over many nearby commanded angles to
        # compare against the closed-form (statistical) prediction.
        n_elements, n_bits = 16, 5
        base_deg = 30.0
        direct_vals = []
        for offset_deg in np.linspace(-2.0, 2.0, 41):
            steer = math.radians(base_deg + offset_deg)
            direct_vals.append(direct_quantized_gain(n_elements, SPACING_M, F0_HZ, steer, n_bits))
        direct_mean = float(np.mean(direct_vals))
        predicted = predicted_gain_from_quantization(
            n_elements, SPACING_M, F0_HZ, math.radians(base_deg), n_bits
        )
        self.assertLess(abs(direct_mean - predicted), 0.25 * predicted)

    def test_zero_bit_depth_quantization_never_exceeds_ideal_bound(self):
        steer = math.radians(45.0)
        gain = direct_quantized_gain(16, SPACING_M, F0_HZ, steer, n_bits=2)
        self.assertLessEqual(gain, 16.0 + 1e-9)
        self.assertGreaterEqual(gain, 0.0)


if __name__ == "__main__":
    unittest.main()
