# Changelog

## 2026-12-26

- Initialized project: `RESEARCH_OBJECTIVE.md`, `HYPOTHESES.md` (H1,
  H2), picked up as opportunity #2 from
  `../Baum_Notes_Breakthrough_Opportunities.md` (single-trigger,
  coherent switched-oscillator THz arrays).
- Built `src/thzswo/swo_element.py` (single gated-resonator element,
  reusing tva-antenna's validated gating physics) and
  `src/thzswo/array_coherence.py` (closed-form random-phase-error
  decoherence formula + full time-domain array simulation),
  validated in `tests/` (12 tests).
- Caught and fixed a normalization mismatch between the closed-form
  and time-domain routes before trusting any experiment result (see
  `METHODOLOGY.md` M1).
- V1: confirmed the standard decoherence law holds for this gated-
  burst array model, and quantified how little THz-frequency jitter
  it takes to fully decorrelate a 16-element array; flagged a genuine
  discrepancy between the closed-form and time-domain routes in the
  moderate-jitter range.
- V2: confirmed a single-shared-trigger architecture recovers
  94.8-99.1% of ideal coherent gain across array sizes 2-64, versus
  0% for independently-triggered elements at a representative 2 ps
  jitter.
- H1, H2 resolved. H3 (beam steering) and H4 (crossover array size)
  added to `EXPERIMENT_BACKLOG.md`, not yet investigated.

## 2026-12-26 (continued)

- Built `src/thzswo/beam_steering.py` (linear-array geometry,
  true-time-delay beam steering via array factor, delay-line
  quantization -> phase-error modeling), validated in
  `tests/test_beam_steering.py` (13 tests, including a direct vs.
  closed-form cross-check averaged over nearby steering angles).
- V3: confirmed per-element programmable delay steers the beam to the
  full ideal gain with perfect delays, and that delay-line
  quantization does add angle-dependent decoherence as H3 asked --
  but at a representative 8-bit delay line that effect is small and
  already dominated by H2's own shared-trigger jitter floor; below
  ~6 bits quantization becomes the dominant decoherence source
  instead.
- H3 resolved. Added item 7 (bit-depth-threshold mapping vs. N and
  max steering angle) to `EXPERIMENT_BACKLOG.md`.

## 2026-12-26 (continued further)

- Built `src/thzswo/crossover_analysis.py` (analytic derivation of a
  closed-form crossover-threshold base skew under V2's sqrt(log2 N)
  shared-trigger skew-scaling law, plus a direct numeric-sweep
  cross-check route) and `src/thzswo/h4_crossover_experiment.py`,
  validated in `tests/test_crossover_analysis.py` (7 tests).
- V4: refuted H4 as literally stated for the actual modeled
  parameters (no crossover array size exists even out to N=2**40 at
  the 50 fs base skew V2 used -- net gain grows unboundedly,
  sublinearly), but confirmed the general law describing exactly when
  a crossover would exist (base skew > 442 fs at 0.3 THz, 8.8x the
  modeled value), cross-checked analytically and numerically.
- H4 resolved. Added item 8 (whether any physically plausible
  splitter design could exceed V4's threshold) to
  `EXPERIMENT_BACKLOG.md`.

## 2026-12-26 (continued once more)

- Built `src/thzswo/skew_scaling_sensitivity.py` (two alternative
  shared-trigger fan-out skew-scaling laws -- linear-in-N and
  constant -- alongside a reimplementation of V2's own sqrt(log2 N)
  law) and `src/thzswo/h5_skew_scaling_experiment.py`, validated in
  `tests/test_skew_scaling_sensitivity.py` (8 tests, including an
  exact reproduction of V2's own N=16/N=64 recovery-fraction numbers).
- V5: confirmed V2's headline recovery-fraction numbers are highly
  sensitive to the fan-out topology assumption -- the same 50 fs base
  skew gives a flat 99.1% recovery forever under an equal-length
  optical splitter, a total collapse to 0% by N=32 under a non-tree
  topology, and V2's own balanced-tree assumption in between.
- H5 resolved. Added item 9 (re-deriving V4's crossover condition
  under each alternative scaling law) to `EXPERIMENT_BACKLOG.md`.

## 2026-12-26 (continued yet again)

- Built `src/thzswo/h6_finite_edge_experiment.py`, reusing
  `array_coherence.py`'s existing `edge_s` parameter (no new physics
  module needed), validated in `tests/test_finite_edge_sensitivity.py`
  (5 tests, including an exact zero-jitter control).
- V6: confirmed a realistic, non-instantaneous switch edge does not
  materially change V1's decoherence law or V2's architecture
  comparison, independent of trigger jitter -- a structural
  consequence of the edge only reshaping each element's own envelope,
  not the relative phase between elements.
- H6 resolved.

## 2026-12-27

- Built `src/thzswo/bit_depth_threshold.py` (closed-form and direct-
  search routes to the delay-line bit-depth threshold) and
  `src/thzswo/h7_bit_depth_threshold_experiment.py`, validated in
  `tests/test_bit_depth_threshold.py` (9 tests).
- V7: confirmed the delay-line bit-depth threshold generalizes V3's
  single (N=16, 60 deg) spot-check -- a closed form exactly matches a
  direct integer search over the actual quantizer at every one of 63
  (N, angle) grid points (N=2 to 1024, 5 to 89 deg), reproducing V3's
  own point exactly (6 bits), and shows the threshold grows about 1
  bit per octave of N and 2-4 bits across the full steering range.
- H7 resolved. Backlog item 7 done.
- Built `src/thzswo/splitter_skew_literature_estimate.py` (literature-
  grounded base-skew estimates for electrical/PCB-based fan-out
  networks, compared against V4's crossover threshold; no new
  physics, reuses `crossover_analysis.py`) and
  `tests/test_splitter_skew_literature_estimate.py` (5 tests).
- V8: confirmed, via cited PCB signal-integrity reference figures
  (SerDes 5-mil length-matching rule, DDR3 DQS-to-clock skew budget,
  a representative 10 Gbps degradation point), that an ordinary
  electrical/PCB-based fan-out network plausibly exceeds V4's 442 fs
  crossover threshold by 2x to over 24x -- unlike the project's own
  modeled, equal-length-by-design optical fan-out, which stays below
  it. This is a desk-check literature comparison, not a new
  simulation, consistent with the project's stated no-hardware scope.
- H8 resolved. Backlog item 8 done.
- Built `src/thzswo/skew_law_crossover_conditions.py` (closed-form
  crossover conditions for H5's `skew_linear_n` and `skew_constant`
  laws, plus a generic numeric-sweep cross-check) and
  `src/thzswo/h9_skew_law_crossover_experiment.py`, validated in
  `tests/test_skew_law_crossover_conditions.py` (9 tests).
- V9: confirmed each alternative skew-scaling law has its own
  crossover condition, qualitatively different in kind from V4's
  threshold: `skew_constant` never crosses over for any base skew,
  `skew_linear_n` always does, at a closed-form N*_crossover = 8.5
  for V2's own 50 fs base skew (matching V5's qualitative "already
  collapsed by N=32" finding). Both forms confirmed against an
  independent numeric sweep.
- H9 resolved. Backlog item 9 done -- all items proposed so far are
  resolved.
