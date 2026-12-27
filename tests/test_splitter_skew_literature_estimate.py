import math

from thzswo.crossover_analysis import crossover_base_skew_threshold_s
from thzswo.splitter_skew_literature_estimate import (
    ELECTRICAL_FANOUT_ESTIMATES,
    MODELED_OPTICAL_BASE_SKEW_S,
    PCB_VELOCITY_SLOW_M_PER_S,
    exceeds_threshold,
    length_mismatch_to_skew_s,
    summarize,
)

F0_HZ = 3.0e11


def test_length_mismatch_to_skew_matches_direct_division():
    assert length_mismatch_to_skew_s(1.0, 2.0) == 0.5
    assert length_mismatch_to_skew_s(0.127e-3, PCB_VELOCITY_SLOW_M_PER_S) == (
        0.127e-3 / PCB_VELOCITY_SLOW_M_PER_S
    )


def test_threshold_matches_v4_value():
    threshold = crossover_base_skew_threshold_s(F0_HZ)
    assert math.isclose(threshold, 4.42e-13, rel_tol=0.02)


def test_modeled_optical_skew_stays_below_threshold():
    assert not exceeds_threshold(MODELED_OPTICAL_BASE_SKEW_S, F0_HZ)


def test_all_electrical_fanout_estimates_exceed_threshold():
    """Every cited real-world electrical/PCB skew figure should exceed
    V4's 442 fs threshold -- this is the numeric content of H8."""
    threshold = crossover_base_skew_threshold_s(F0_HZ)
    for name, (skew_s, _source) in ELECTRICAL_FANOUT_ESTIMATES.items():
        assert skew_s > threshold, f"{name} unexpectedly below threshold"


def test_summarize_rows_are_internally_consistent():
    rows = summarize(F0_HZ)
    names = {row["name"] for row in rows}
    assert "modeled_optical_fanout (V2)" in names
    for row in rows:
        assert row["exceeds_threshold"] == (row["skew_s"] > row["threshold_s"])
        assert math.isclose(row["ratio_to_threshold"], row["skew_s"] / row["threshold_s"])
    optical_row = next(r for r in rows if r["name"] == "modeled_optical_fanout (V2)")
    assert not optical_row["exceeds_threshold"]
