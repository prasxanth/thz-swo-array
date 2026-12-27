"""Generates every figure used in paper.tex, directly from the project's
own simulation code (src/thzswo/*.py) -- no numbers are hand-copied from
the paper's tables. Uses the same Okabe-Ito colorblind-safe palette and
publication style as the sibling tva-antenna project's own
paper/figures/make_figures.py, for a consistent look across this research
program's papers. Run with the repo's figure-generation venv:

    .venv_figs/bin/python paper/figures/make_figures.py

Writes PDF (vector, for LaTeX inclusion) and PNG (quick preview) into
paper/figures/.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

REPO_ROOT = Path(__file__).resolve().parents[2]
SRC = REPO_ROOT / "src"
sys.path.insert(0, str(SRC))

from thzswo.array_coherence import closed_form_coherent_gain, phase_error_from_timing_jitter, simulate_combined_power  # noqa: E402
from thzswo.jitter_budget_experiment import (  # noqa: E402
    F0_HZ, Q, GATE_DURATION_S, INDEPENDENT_JITTER_S, SHARED_BASE_SKEW_S,
    shared_trigger_skew_std_s,
)
from thzswo.beam_steering import (  # noqa: E402
    SPEED_OF_LIGHT_M_PER_S, predicted_gain_from_quantization, quantize_delays_s,
    required_delays_s,
)
from thzswo.bit_depth_threshold import threshold_bits_analytic  # noqa: E402
from thzswo.crossover_analysis import shared_trigger_skew_std_s_generic, sweep_net_gain, crossover_base_skew_threshold_s  # noqa: E402
from thzswo.skew_scaling_sensitivity import skew_sqrt_log2, skew_linear_n, skew_constant, gain_and_recovery  # noqa: E402
from thzswo.skew_law_crossover_conditions import sweep_net_gain_generic, linear_n_crossover_n_star  # noqa: E402
from thzswo.splitter_skew_literature_estimate import summarize  # noqa: E402

OUT = Path(__file__).resolve().parent
OUT.mkdir(exist_ok=True)

# ----------------------------------------------------------------------
# Shared publication style (identical palette/rcParams to tva-antenna's
# paper/figures/make_figures.py)
# ----------------------------------------------------------------------
COLOR = {
    "blue": "#0072B2",
    "orange": "#E69F00",
    "green": "#009E73",
    "red": "#D55E00",
    "purple": "#CC79A7",
    "skyblue": "#56B4E9",
    "yellow": "#CCA300",
    "gray": "#6B6B6B",
    "black": "#222222",
}

plt.rcParams.update({
    "text.usetex": True,
    "text.latex.preamble": r"\usepackage{amsmath}\usepackage{amssymb}",
    "font.family": "serif",
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.labelsize": 9.5,
    "xtick.labelsize": 8.5,
    "ytick.labelsize": 8.5,
    "legend.fontsize": 8,
    "axes.edgecolor": "#444444",
    "axes.linewidth": 0.8,
    "axes.grid": True,
    "grid.color": "#DDDDDD",
    "grid.linewidth": 0.6,
    "axes.axisbelow": True,
    "figure.dpi": 300,
    "savefig.dpi": 300,
    "savefig.bbox": "tight",
    "savefig.pad_inches": 0.03,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def style_axes(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def save(fig, name):
    fig.savefig(OUT / f"{name}.pdf")
    fig.savefig(OUT / f"{name}.png")
    plt.close(fig)
    print(f"wrote {name}.pdf / .png")


# ========================================================================
# Fig 1 (Part I, core claim): V1 decoherence law + V2 architecture comparison
# ========================================================================

def fig_core_claim():
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.7))

    # (a) V1: coherent gain vs independent jitter, closed-form vs simulated
    ax = axes[0]
    period_s = 1.0 / F0_HZ
    jitter_grid_s = np.linspace(0.0, 1.2 * period_s, 25)
    n_fixed = 16
    rng = np.random.default_rng(2026)
    closed = [closed_form_coherent_gain(n_fixed, phase_error_from_timing_jitter(np.array([j]), F0_HZ)[0])
              for j in jitter_grid_s]
    spot_jitters = [0.0, 5e-14, 1.5e-13, 5e-13, 1.0e-12, 2.0e-12]
    sim = [simulate_combined_power(n_fixed, F0_HZ, Q, GATE_DURATION_S, j, rng, n_trials=200)
           for j in spot_jitters]
    ax.plot(np.array(jitter_grid_s) / period_s, closed, color=COLOR["blue"], lw=1.8, label="closed-form")
    ax.plot(np.array(spot_jitters) / period_s, sim, "o", color=COLOR["red"], ms=4, label="time-domain sim")
    ax.set_xlabel(r"jitter / carrier period")
    ax.set_ylabel(r"coherent gain, $N=16$")
    ax.set_title("(a) V1: decoherence vs.\\ jitter")
    ax.legend(frameon=False, loc="upper right")
    style_axes(ax)

    # (b) V2: recovery fraction vs N, independent vs shared
    ax = axes[1]
    n_values = np.array([2, 4, 8, 16, 32, 64])
    sigma_indep = phase_error_from_timing_jitter(np.array([INDEPENDENT_JITTER_S]), F0_HZ)[0]
    recov_indep, recov_shared = [], []
    for n in n_values:
        g_indep = closed_form_coherent_gain(int(n), sigma_indep)
        sigma_shared = phase_error_from_timing_jitter(np.array([shared_trigger_skew_std_s(int(n))]), F0_HZ)[0]
        g_shared = closed_form_coherent_gain(int(n), sigma_shared)
        recov_indep.append((g_indep - 1.0) / (n - 1.0) * 100.0)
        recov_shared.append((g_shared - 1.0) / (n - 1.0) * 100.0)
    ax.plot(n_values, recov_shared, "o-", color=COLOR["green"], lw=1.8, ms=4, label="shared trigger")
    ax.plot(n_values, recov_indep, "o-", color=COLOR["red"], lw=1.8, ms=4, label="independent trigger")
    ax.set_xscale("log", base=2)
    ax.set_xlabel(r"array size $N$")
    ax.set_ylabel(r"recovery fraction (\%)")
    ax.set_title("(b) V2: independent vs.\\ shared")
    ax.legend(frameon=False, loc="center right")
    ax.set_ylim(-5, 105)
    style_axes(ax)

    fig.tight_layout()
    save(fig, "fig_core_claim")


# ========================================================================
# Fig 2 (Part II, what you can build on it): V3 steering + V7 precision budget
# ========================================================================

def fig_steering_and_precision():
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 2.7))

    f0 = F0_HZ
    wavelength = SPEED_OF_LIGHT_M_PER_S / f0
    spacing = wavelength / 2.0
    n_fixed = 16
    shared_sigma = phase_error_from_timing_jitter(np.array([shared_trigger_skew_std_s(n_fixed)]), f0)[0]

    # (a) V3: gain vs steering angle, ideal vs 8-bit quantized (+shared jitter)
    ax = axes[0]
    angles_deg = np.linspace(0.0, 60.0, 25)
    gain_8bit = [predicted_gain_from_quantization(n_fixed, spacing, f0, math.radians(a), 8,
                                                    extra_phase_error_std_rad=shared_sigma)
                 for a in angles_deg]
    ax.axhline(n_fixed, color=COLOR["gray"], lw=1.2, ls="--", label="ideal (no jitter)")
    ax.plot(angles_deg, gain_8bit, color=COLOR["blue"], lw=1.8, label="8-bit + shared jitter")
    ax.set_xlabel(r"steering angle (deg)")
    ax.set_ylabel(r"coherent gain, $N=16$")
    ax.set_title("(a) V3: steering vs.\\ quantization")
    ax.legend(frameon=False, loc="lower left")
    ax.set_ylim(0, n_fixed * 1.1)
    style_axes(ax)

    # (b) V7: bit-depth threshold vs N, at several steering angles
    ax = axes[1]
    n_values = np.array([2, 4, 8, 16, 32, 64, 128, 256, 1024])
    angle_colors = {5.0: COLOR["blue"], 30.0: COLOR["green"], 60.0: COLOR["orange"], 89.0: COLOR["red"]}
    for angle_deg, color in angle_colors.items():
        bits = [threshold_bits_analytic(int(n), spacing, math.radians(angle_deg), SHARED_BASE_SKEW_S)
                for n in n_values]
        ax.plot(n_values, bits, "o-", color=color, lw=1.6, ms=3.5, label=f"{angle_deg:.0f}$^\\circ$")
    ax.set_xscale("log", base=2)
    ax.set_xlabel(r"array size $N$")
    ax.set_ylabel(r"min.\ delay-line bits")
    ax.set_title("(b) V7: precision budget")
    ax.legend(frameon=False, loc="upper left", title="steer angle")
    style_axes(ax)

    fig.tight_layout()
    save(fig, "fig_steering_and_precision")


# ========================================================================
# Fig 3 (Part II, V8): literature skew estimates vs V4's crossover threshold
# ========================================================================

def fig_hardware_reality_check():
    rows = summarize(F0_HZ)
    labels = {
        "pcb_5mil_diffpair_rule": "PCB 5-mil\ndiff-pair rule",
        "ddr3_dqs_clock_skew_budget": "DDR3 DQS-\nclock budget",
        "10gbps_noticeable_degradation": "10 Gbps\ndegradation pt.",
        "modeled_optical_fanout (V2)": "modeled optical\nfan-out (V2)",
    }
    order = ["modeled_optical_fanout (V2)", "pcb_5mil_diffpair_rule",
             "ddr3_dqs_clock_skew_budget", "10gbps_noticeable_degradation"]
    rows_by_name = {r["name"]: r for r in rows}
    skews_fs = [rows_by_name[n]["skew_s"] * 1e15 for n in order]
    colors = [COLOR["green"] if not rows_by_name[n]["exceeds_threshold"] else COLOR["red"] for n in order]
    threshold_fs = crossover_base_skew_threshold_s(F0_HZ) * 1e15

    fig, ax = plt.subplots(figsize=(4.4, 2.9))
    bars = ax.bar(range(len(order)), skews_fs, color=colors, width=0.6, zorder=3)
    ax.axhline(threshold_fs, color=COLOR["black"], lw=1.3, ls="--", zorder=4,
               label=f"V4 threshold ({threshold_fs:.0f} fs)")
    ax.set_yscale("log")
    ax.set_xticks(range(len(order)))
    ax.set_xticklabels([labels[n] for n in order], fontsize=7.5)
    ax.set_ylabel(r"equivalent base skew (fs)")
    ax.set_title("V8: hardware skew vs.\\ threshold")
    ax.legend(frameon=False, loc="upper left", fontsize=7.5)
    style_axes(ax)

    fig.tight_layout()
    save(fig, "fig_hardware_reality_check")


# ========================================================================
# Fig 4 (Part III, how fragile): V4 crossover, V5 topology sensitivity,
# V9 closed-form conditions
# ========================================================================

def fig_fragility():
    fig, axes = plt.subplots(1, 3, figsize=(9.6, 2.7))

    # (a) V4: net gain vs N (log-log) at the modeled base skew, no crossover
    ax = axes[0]
    n_grid = np.unique(np.logspace(0, 12, 60, base=2).astype(np.int64))
    gains = sweep_net_gain(F0_HZ, SHARED_BASE_SKEW_S, n_grid)
    ax.loglog(n_grid, gains, color=COLOR["blue"], lw=1.8, label="net gain (50 fs)")
    ax.loglog(n_grid, n_grid, color=COLOR["gray"], lw=1.0, ls="--", label=r"ideal $N$")
    ax.set_xlabel(r"array size $N$")
    ax.set_ylabel(r"net coherent gain")
    ax.set_title("(a) V4: no crossover")
    ax.legend(frameon=False, loc="upper left", fontsize=7)
    style_axes(ax)

    # (b) V5: recovery fraction vs N under three skew-scaling laws
    ax = axes[1]
    n_values = np.array([2, 4, 8, 16, 32, 64, 256, 1024], dtype=float)
    laws = {
        r"$\sqrt{\log_2 N}$ (V2)": (skew_sqrt_log2, COLOR["blue"]),
        "linear\\_n": (skew_linear_n, COLOR["red"]),
        "constant": (skew_constant, COLOR["green"]),
    }
    for label, (fn, color) in laws.items():
        recov = [gain_and_recovery(n, F0_HZ, SHARED_BASE_SKEW_S, fn)[1] * 100.0 for n in n_values]
        ax.plot(n_values, recov, "o-", color=color, lw=1.6, ms=3.5, label=label)
    ax.set_xscale("log", base=2)
    ax.set_xlabel(r"array size $N$")
    ax.set_ylabel(r"recovery fraction (\%)")
    ax.set_title("(b) V5: topology sensitivity")
    ax.legend(frameon=False, loc="center left", fontsize=7)
    ax.set_ylim(-5, 105)
    style_axes(ax)

    # (c) V9: linear_n gain vs N, interior maximum at the closed-form N*
    ax = axes[2]
    n_grid2 = np.arange(1, 40)
    gains2 = sweep_net_gain_generic(F0_HZ, SHARED_BASE_SKEW_S, n_grid2, skew_linear_n)
    n_star = linear_n_crossover_n_star(F0_HZ, SHARED_BASE_SKEW_S)
    ax.plot(n_grid2, gains2, color=COLOR["red"], lw=1.8, label="linear\\_n gain")
    ax.axvline(n_star, color=COLOR["black"], lw=1.2, ls="--", label=f"$N^*={n_star:.1f}$")
    ax.set_xlabel(r"array size $N$")
    ax.set_ylabel(r"net coherent gain")
    ax.set_title("(c) V9: closed-form $N^*$")
    ax.legend(frameon=False, loc="upper right", fontsize=7)
    style_axes(ax)

    fig.tight_layout()
    save(fig, "fig_fragility")


if __name__ == "__main__":
    fig_core_claim()
    fig_steering_and_precision()
    fig_hardware_reality_check()
    fig_fragility()
