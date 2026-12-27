"""H8: does any physically plausible splitter/fan-out network design
exceed V4's derived crossover-threshold base skew (442 fs at 0.3 THz)?

V4 found the project's modeled 50 fs single-stage base skew sits 8.8x
below the threshold (`crossover_analysis.crossover_base_skew_threshold_s`)
at which a crossover array size would appear under V2's own
sqrt(log2(N)) scaling law. That 50 fs figure was explicitly flagged
(V2's caveats) as representative of an equal-length-by-design optical/
photonic fan-out, not a measured value. This module is a literature-
grounded order-of-magnitude check, not a new simulation: does a
*different*, physically ordinary splitter technology -- specifically
the lossy electrical trace/PCB-based distribution network backlog item
8 names -- plausibly land above that threshold instead?

This project's stated scope excludes hardware and commercial EM
solvers (RESEARCH_OBJECTIVE.md); the figures below are taken directly
from standard, cited PCB and photonic signal-integrity references, not
measured or simulated here. They are converted to an equivalent
single-stage base skew the same way the rest of this project measures
timing: a path-length (or already-quoted timing) mismatch divided by
the distribution medium's propagation velocity.

Sources (see VALIDATED_KNOWLEDGE.md V8 for the full citations):
- FR4 stripline/microstrip propagation delay: ~140-180 ps/inch
  (Intel AN 958/AN 672, Analog Devices MT-094) -> velocity ~1.4e8 to
  1.8e8 m/s.
- PCB differential-pair intra-pair length-matching rule of thumb:
  <5 mils (Microchip SerDes layout guidance).
- DDR3 DQS-to-clock skew budget: 5 ps (Intel memory-interface
  guidelines).
- Representative "noticeable degradation" skew at 10 Gbps: 10-15 ps,
  corresponding to ~1-2 mm of FR4 length mismatch.
"""
from __future__ import annotations

import math

from .crossover_analysis import crossover_base_skew_threshold_s

MIL_TO_M = 0.0254e-3
PCB_VELOCITY_FAST_M_PER_S = 1.8e8   # low-delay end (~140 ps/in, microstrip)
PCB_VELOCITY_SLOW_M_PER_S = 1.4e8   # high-delay end (~180 ps/in, stripline)


def length_mismatch_to_skew_s(length_mismatch_m: float, velocity_m_per_s: float) -> float:
    """Convert a path-length mismatch to a timing skew at the given
    propagation velocity -- the same length/velocity relation V3's
    `required_delays_s` uses for the array's own element geometry."""
    return length_mismatch_m / velocity_m_per_s


# Candidate single-stage base-skew estimates for a lossy electrical
# fan-out network, each (skew_s, description, source). The "5-mil
# rule" and "1-2 mm FR4" entries are length mismatches converted via
# the slower (stripline) velocity, a conservative (larger-skew) choice
# consistent with the project's other worst-case-leaning assumptions.
ELECTRICAL_FANOUT_ESTIMATES = {
    "pcb_5mil_diffpair_rule": (
        length_mismatch_to_skew_s(5.0 * MIL_TO_M, PCB_VELOCITY_SLOW_M_PER_S),
        "Microchip SerDes layout guidance: <5 mil intra-differential-pair "
        "length matching, converted via stripline FR4 propagation velocity.",
    ),
    "ddr3_dqs_clock_skew_budget": (
        5.0e-12,
        "Intel DDR3 memory-interface guideline: 5 ps DQS-to-clock skew budget "
        "(quoted directly as a timing figure, not converted from length).",
    ),
    "10gbps_noticeable_degradation": (
        length_mismatch_to_skew_s(1.5e-3, PCB_VELOCITY_SLOW_M_PER_S),
        "Representative 1.5 mm FR4 length mismatch at which signal-integrity "
        "sources report noticeably degraded 10 Gbps performance.",
    ),
}

# The project's own modeled value (V2), representative of an
# equal-length-by-design optical/photonic fan-out, included for
# contrast -- this is the one entry expected to stay BELOW threshold.
MODELED_OPTICAL_BASE_SKEW_S = 5.0e-14


def exceeds_threshold(base_skew_s: float, f0_hz: float) -> bool:
    return base_skew_s > crossover_base_skew_threshold_s(f0_hz)


def summarize(f0_hz: float) -> list[dict]:
    threshold = crossover_base_skew_threshold_s(f0_hz)
    rows = []
    all_estimates = dict(ELECTRICAL_FANOUT_ESTIMATES)
    all_estimates["modeled_optical_fanout (V2)"] = (
        MODELED_OPTICAL_BASE_SKEW_S,
        "This project's modeled single-stage base skew (V2), representative "
        "of an equal-length-by-design optical/photonic splitter.",
    )
    for name, (skew_s, source) in all_estimates.items():
        rows.append(dict(
            name=name, skew_s=skew_s, threshold_s=threshold,
            ratio_to_threshold=skew_s / threshold,
            exceeds_threshold=exceeds_threshold(skew_s, f0_hz),
            source=source,
        ))
    return rows


def run() -> None:
    f0_hz = 3.0e11
    threshold = crossover_base_skew_threshold_s(f0_hz)
    print(f"Crossover base-skew threshold at f0={f0_hz:.3e} Hz: {threshold:.3e} s")
    print()
    for row in summarize(f0_hz):
        verdict = "EXCEEDS" if row["exceeds_threshold"] else "below"
        print(f"{row['name']:>32}: {row['skew_s']:.3e} s "
              f"({row['ratio_to_threshold']:.2f}x threshold) -- {verdict}")
        print(f"{'':>32}  {row['source']}")


if __name__ == "__main__":
    run()
