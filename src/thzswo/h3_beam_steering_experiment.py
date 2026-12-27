"""H3 experiment: does phase-programmable per-row trigger delay let the
array steer its beam, and does the steering angle interact with the
jitter/coherence budget established in H1/H2 (via finite delay-line
quantization)?

Operating point: same f0/array sizes as jitter_budget_experiment.py.
Element spacing is lambda0/2 at f0 (standard choice avoiding grating
lobes for any steering angle up to +/-90 deg). The delay line steering
each element is modeled as an n_bits uniform quantizer spanning
[0, tau_max(steer_angle)] -- a representative, not measured, digital
delay-line design (see Caveats in VALIDATED_KNOWLEDGE.md V3).
"""
from __future__ import annotations

import math

from .array_coherence import phase_error_from_timing_jitter
from .beam_steering import (
    SPEED_OF_LIGHT_M_PER_S,
    direct_quantized_gain,
    predicted_gain_from_quantization,
    quantization_phase_error_std_rad,
    quantize_delays_s,
    required_delays_s,
)
from .jitter_budget_experiment import F0_HZ, shared_trigger_skew_std_s

WAVELENGTH_M = SPEED_OF_LIGHT_M_PER_S / F0_HZ
SPACING_M = WAVELENGTH_M / 2.0

H3_N_FIXED = 16
H3_N_BITS = 8
H3_STEERING_SWEEP_DEG = (0.0, 5.0, 15.0, 30.0, 45.0, 60.0)

H3_BITS_SWEEP = (4, 6, 8, 10, 12)
H3_BITS_STEER_DEG = 45.0


def run_h3_steering_sweep() -> list[dict]:
    """Sweep steering angle at fixed N and delay-line bit depth, tracking
    how much of H3_N_FIXED's ideal gain survives quantization alone, and
    how that combines with H2's shared-trigger fan-out jitter (already
    present in any real array regardless of steering)."""
    shared_sigma = phase_error_from_timing_jitter(
        __import__("numpy").array([shared_trigger_skew_std_s(H3_N_FIXED)]), F0_HZ
    )[0]
    rows = []
    for angle_deg in H3_STEERING_SWEEP_DEG:
        steer = math.radians(angle_deg)
        commanded = required_delays_s(H3_N_FIXED, SPACING_M, steer)
        _, lsb = quantize_delays_s(commanded, H3_N_BITS)
        sigma_quant = quantization_phase_error_std_rad(lsb, F0_HZ)
        gain_quant_only = predicted_gain_from_quantization(H3_N_FIXED, SPACING_M, F0_HZ, steer, H3_N_BITS)
        gain_with_shared_jitter = predicted_gain_from_quantization(
            H3_N_FIXED, SPACING_M, F0_HZ, steer, H3_N_BITS, extra_phase_error_std_rad=shared_sigma
        )
        gain_direct = direct_quantized_gain(H3_N_FIXED, SPACING_M, F0_HZ, steer, H3_N_BITS)
        rows.append(dict(
            angle_deg=angle_deg, max_delay_s=float(commanded[-1]), lsb_s=lsb,
            sigma_quant_rad=sigma_quant, ideal_gain=float(H3_N_FIXED),
            gain_quant_only=gain_quant_only, gain_with_shared_jitter=gain_with_shared_jitter,
            gain_direct=gain_direct,
        ))
    return rows


def run_h3_bit_depth_sweep() -> list[dict]:
    """At a fixed, representative steering angle, sweep delay-line bit
    depth to see how many bits are needed to make quantization-induced
    decoherence negligible relative to H2's shared-trigger jitter floor."""
    steer = math.radians(H3_BITS_STEER_DEG)
    shared_sigma = phase_error_from_timing_jitter(
        __import__("numpy").array([shared_trigger_skew_std_s(H3_N_FIXED)]), F0_HZ
    )[0]
    rows = []
    for n_bits in H3_BITS_SWEEP:
        commanded = required_delays_s(H3_N_FIXED, SPACING_M, steer)
        _, lsb = quantize_delays_s(commanded, n_bits)
        sigma_quant = quantization_phase_error_std_rad(lsb, F0_HZ)
        gain = predicted_gain_from_quantization(
            H3_N_FIXED, SPACING_M, F0_HZ, steer, n_bits, extra_phase_error_std_rad=shared_sigma
        )
        rows.append(dict(n_bits=n_bits, lsb_s=lsb, sigma_quant_rad=sigma_quant,
                          sigma_shared_rad=shared_sigma, gain_with_shared_jitter=gain))
    return rows


def run() -> None:
    print(f"Operating point: f0={F0_HZ:.3e} Hz, spacing={SPACING_M:.3e} m (lambda0/2), "
          f"N={H3_N_FIXED}, delay-line bits={H3_N_BITS}")
    print()

    print("=== H3a: coherent gain in the steered direction vs. steering angle ===")
    print(f"{'angle(deg)':>10} {'max delay(s)':>13} {'LSB(s)':>10} {'sigma_q(rad)':>13} "
          f"{'ideal':>7} {'quant-only':>11} {'+shared jit':>11} {'direct':>8}")
    for row in run_h3_steering_sweep():
        print(f"{row['angle_deg']:>10.1f} {row['max_delay_s']:>13.3e} {row['lsb_s']:>10.3e} "
              f"{row['sigma_quant_rad']:>13.4f} {row['ideal_gain']:>7.1f} "
              f"{row['gain_quant_only']:>11.4f} {row['gain_with_shared_jitter']:>11.4f} "
              f"{row['gain_direct']:>8.4f}")

    print()
    print(f"=== H3b: delay-line bit depth needed at steer={H3_BITS_STEER_DEG} deg "
          f"(shared-trigger jitter floor included) ===")
    print(f"{'bits':>5} {'LSB(s)':>10} {'sigma_q(rad)':>13} {'sigma_shared(rad)':>18} {'gain':>8}")
    for row in run_h3_bit_depth_sweep():
        print(f"{row['n_bits']:>5} {row['lsb_s']:>10.3e} {row['sigma_quant_rad']:>13.4f} "
              f"{row['sigma_shared_rad']:>18.4f} {row['gain_with_shared_jitter']:>8.4f}")


if __name__ == "__main__":
    run()
