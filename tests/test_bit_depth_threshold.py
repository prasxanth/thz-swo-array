import math

import numpy as np
import pytest

from thzswo.array_coherence import phase_error_from_timing_jitter
from thzswo.beam_steering import SPEED_OF_LIGHT_M_PER_S
from thzswo.bit_depth_threshold import threshold_bits_analytic, threshold_bits_numeric
from thzswo.jitter_budget_experiment import F0_HZ, SHARED_BASE_SKEW_S, shared_trigger_skew_std_s

WAVELENGTH_M = SPEED_OF_LIGHT_M_PER_S / F0_HZ
SPACING_M = WAVELENGTH_M / 2.0


def _sigma_shared(n_elements: int) -> float:
    return phase_error_from_timing_jitter(
        np.array([shared_trigger_skew_std_s(n_elements)]), F0_HZ
    )[0]


def test_broadside_threshold_is_zero():
    assert threshold_bits_analytic(16, SPACING_M, 0.0, SHARED_BASE_SKEW_S) == 0.0
    assert threshold_bits_numeric(16, SPACING_M, F0_HZ, 0.0, _sigma_shared(16)) == 0


def test_single_element_threshold_is_zero():
    assert threshold_bits_analytic(1, SPACING_M, math.radians(45.0), SHARED_BASE_SKEW_S) == 0.0


def test_threshold_increases_with_steering_angle():
    bits = [
        threshold_bits_analytic(16, SPACING_M, math.radians(a), SHARED_BASE_SKEW_S)
        for a in (5.0, 30.0, 60.0, 89.0)
    ]
    assert bits == sorted(bits)
    assert bits[0] < bits[-1]


def test_threshold_increases_with_array_size():
    theta = math.radians(45.0)
    bits = [
        threshold_bits_analytic(n, SPACING_M, theta, SHARED_BASE_SKEW_S)
        for n in (4, 16, 64, 256)
    ]
    assert bits == sorted(bits)
    assert bits[0] < bits[-1]


@pytest.mark.parametrize("n_elements", (2, 4, 16, 64, 256))
@pytest.mark.parametrize("angle_deg", (5.0, 30.0, 60.0, 89.0))
def test_analytic_matches_direct_numeric_search(n_elements, angle_deg):
    theta = math.radians(angle_deg)
    analytic = threshold_bits_analytic(n_elements, SPACING_M, theta, SHARED_BASE_SKEW_S)
    numeric = threshold_bits_numeric(n_elements, SPACING_M, F0_HZ, theta, _sigma_shared(n_elements))
    assert numeric == math.ceil(analytic)


def test_reproduces_v3_operating_point_order_of_magnitude():
    """V3 found 8 bits negligible and 4-6 bits clearly insufficient at
    N=16, steering to 60 deg. The threshold should fall in that range."""
    theta = math.radians(60.0)
    analytic = threshold_bits_analytic(16, SPACING_M, theta, SHARED_BASE_SKEW_S)
    assert 4.0 < analytic < 8.0


def test_more_bits_than_threshold_meets_budget_fewer_do_not():
    n_elements, angle_deg = 16, 60.0
    theta = math.radians(angle_deg)
    sigma_shared = _sigma_shared(n_elements)
    threshold = threshold_bits_numeric(n_elements, SPACING_M, F0_HZ, theta, sigma_shared)

    from thzswo.beam_steering import quantization_phase_error_std_rad, quantize_delays_s, required_delays_s

    commanded = required_delays_s(n_elements, SPACING_M, theta)
    _, lsb_below = quantize_delays_s(commanded, threshold - 1)
    _, lsb_at = quantize_delays_s(commanded, threshold)
    sigma_below = quantization_phase_error_std_rad(lsb_below, F0_HZ)
    sigma_at = quantization_phase_error_std_rad(lsb_at, F0_HZ)
    assert sigma_below > sigma_shared
    assert sigma_at <= sigma_shared
