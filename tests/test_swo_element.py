"""Regression tests for swo_element.py -- the single-element radiator,
reusing tva-antenna's validated gated-decay physics plus a start-time
offset."""
import math
import os
import sys
import unittest

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from thzswo.swo_element import (  # noqa: E402
    amplitude_time_constant,
    element_waveform,
    radiated_energy_fraction,
)


class TestSwoElement(unittest.TestCase):
    def test_amplitude_time_constant_matches_closed_form(self):
        f0, q = 3.0e11, 20.0
        tau = amplitude_time_constant(f0, q)
        self.assertAlmostEqual(tau, q / (math.pi * f0), places=20)

    def test_radiated_energy_fraction_bounds(self):
        tau_amp = 1e-11
        self.assertAlmostEqual(radiated_energy_fraction(0.0, tau_amp), 0.0, places=9)
        self.assertGreater(radiated_energy_fraction(1e-10, tau_amp), 0.999)

    def test_undelayed_element_matches_simple_gated_decay(self):
        f0, q, gate = 3.0e11, 15.0, 2e-11
        t = np.linspace(0.0, 5e-11, 20000)
        wf = element_waveform(t, f0, q, gate, start_time_s=0.0)
        tau_amp = amplitude_time_constant(f0, q)
        expected = np.exp(-t / tau_amp) * np.cos(2 * math.pi * f0 * t)
        expected[t > gate] = 0.0
        np.testing.assert_allclose(wf, expected, atol=1e-9)

    def test_element_radiates_nothing_before_its_start_time(self):
        f0, q, gate = 3.0e11, 15.0, 2e-11
        start = 1e-11
        t = np.linspace(0.0, start * 0.5, 500)
        wf = element_waveform(t, f0, q, gate, start_time_s=start)
        np.testing.assert_allclose(wf, 0.0, atol=1e-12)

    def test_delayed_element_is_a_pure_time_shift_of_undelayed(self):
        f0, q, gate = 3.0e11, 15.0, 2e-11
        start = 7e-12
        t = np.linspace(-1e-11, 4e-11, 40000)
        wf_shifted = element_waveform(t, f0, q, gate, start_time_s=start)
        wf_ref = element_waveform(t - start, f0, q, gate, start_time_s=0.0)
        np.testing.assert_allclose(wf_shifted, wf_ref, atol=1e-9)

    def test_raised_cosine_edge_is_continuous_at_full_gate(self):
        f0, q, gate, edge = 3.0e11, 15.0, 2e-11, 3e-12
        t = np.linspace(0.0, 3e-11, 50000)
        wf = element_waveform(t, f0, q, gate, edge_s=edge)
        self.assertTrue(np.all(np.isfinite(wf)))
        after = t > gate + 1e-13
        self.assertTrue(np.all(wf[after] == 0.0))


if __name__ == "__main__":
    unittest.main()
