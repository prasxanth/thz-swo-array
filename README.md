# thz-swo-array: can a single shared trigger make a switched-oscillator THz array coherent?

A from-scratch simulation research project, sibling to `../sem-ai/`,
`../tva-antenna/`, and `../em-implosion-theranostic/`, following the
same RSI (Recursive Self-Improving) research protocol: persistent
research-state files, local-only git checkpoints, and write-ups of
refuted results alongside confirmed ones.

## The question

Baum's planar switched-oscillator (SWO) elements radiate tens of
watts per element at THz frequencies (SSN 532, 539), with useful
atmospheric transmission windows at 0.205, 0.30, and 0.405 THz (THZM
2). Arrays of such elements exist (SSN 542), but Baum identified, and
developed a correlation-based way to measure, the key limitation for
coherent array operation: inter-element switch timing jitter (SwN 34,
SSN 540) -- he did not solve the architectural problem of reducing
that jitter itself.

This project asks: does distributing a **single shared trigger
pulse** to every array element, instead of triggering each
independently, reduce effective inter-element timing jitter enough
to recover most of the array's ideal coherent gain? See
`../Baum_Notes_Breakthrough_Opportunities.md` opportunity #2 for the
original brainstorm this project picks up, and `RESEARCH_OBJECTIVE.md`
for the full research question and its stated scope limits.

## Scope, stated up front

This is a from-scratch numerical simulation of a reduced-order model
(gated-resonator elements, the identical single-element mechanism
already validated in `../tva-antenna/`, combined via array-factor
summation with injected per-element timing jitter) -- no commercial
EM solver, no fabricated switched-oscillator array, no hardware. Any
claim here is about this simulation, not about a built or measured
THz array. See `RESEARCH_OBJECTIVE.md` for the full scope statement.

## What's been found so far

**V1 (confirmed):** does switch timing jitter degrade an SWO array's
coherent combined power according to the standard random-phase-error
decoherence law? Yes, closely tracking the closed-form law's shape,
and at a 0.3 THz carrier (3.33 ps period) even sub-picosecond jitter
already cuts coherent gain substantially -- gain at a 16-element array
drops from the ideal 16.0 to 7.2 (closed-form) at just 0.5 ps jitter
(15% of one period), and is essentially fully decorrelated by 2 ps
(60% of one period). A genuine, reported discrepancy: the full
time-domain simulation consistently shows somewhat MORE decoherence
than the idealized narrowband closed-form formula in the moderate-
jitter range -- the real burst's finite bandwidth means different
frequency components pick up slightly different phase error from the
same timing offset, an effect the single-frequency phasor model
can't capture. See `VALIDATED_KNOWLEDGE.md` V1.

**V2 (confirmed):** does a single-shared-trigger architecture recover
most of the coherent gain that independently-triggered elements lose
to decoherence? Yes, dramatically: at a representative 2 ps
independent-switch jitter (already fully decorrelating per V1),
independently triggered elements recover 0% of the available gain at
every array size tested (N=2 to 64) -- the array behaves as N
unrelated sources. A single-shared-trigger architecture, modeling
only the small residual path-length skew of a splitter/fan-out
network, recovers 94.8-99.1% of the ideal coherent gain across the
same range. This is the project's core "leap" confirmed: the
bottleneck is architectural (how the trigger reaches each element),
not a fundamental limit of the switch technology itself. See
`VALIDATED_KNOWLEDGE.md` V2.

## Project layout

- `src/thzswo/swo_element.py` -- single gated-resonator radiating
  element (reuses tva-antenna's validated amplitude-decay and gating
  physics, adds a per-element start-time offset).
- `src/thzswo/array_coherence.py` -- N-element coherent combining
  under timing jitter: a closed-form random-phase-error gain formula
  and a full time-domain gated-burst simulation, cross-validated
  against each other.
- `src/thzswo/jitter_budget_experiment.py` -- V1/V2's experiment
  script.
- `tests/` -- regression tests for both physics modules, including
  the independent Monte Carlo phasor-sum cross-check of the
  closed-form formula.
- Research-state files: `RESEARCH_OBJECTIVE.md`, `HYPOTHESES.md`,
  `VALIDATED_KNOWLEDGE.md`, `FAILED_EXPERIMENTS.md`,
  `METHODOLOGY.md`, `EXPERIMENT_BACKLOG.md`, `CHANGELOG.md`.

## Running things

```
cd thz-swo-array
/usr/bin/python3 tests/test_swo_element.py
/usr/bin/python3 tests/test_array_coherence.py
PYTHONPATH=src /usr/bin/python3 -m thzswo.jitter_budget_experiment
```

No external dependencies beyond `numpy`.
