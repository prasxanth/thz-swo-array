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
