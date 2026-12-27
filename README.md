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

**V3 (confirmed):** does phase-programmable per-row trigger delay let
the array steer its beam, and does steering angle interact with the
jitter/coherence budget from V1/V2? Yes to both: perfect delays steer
the beam to the full ideal gain at every angle tested, and a real
delay line's finite bit depth does add angle-dependent decoherence --
but at a representative 8-bit delay line that effect is small (16.000
to 15.968 across a 0-60 deg sweep) and already negligible next to
V2's own shared-trigger jitter floor (15.476). Below about 6 bits,
quantization becomes the dominant decoherence source instead. See
`VALIDATED_KNOWLEDGE.md` V3.

**V4 (refuted as stated; general law confirmed):** is there a
crossover array size where V2's shared-trigger architecture stops
helping and starts hurting net coherent gain? Not at the actual
modeled parameters -- net gain keeps growing even out to N=2**40,
far beyond anything buildable. But the question has a precise general
answer: a crossover exists if and only if the splitter network's
single-stage skew exceeds a derived threshold (442 fs at 0.3 THz) --
V2's modeled 50 fs value sits 8.8x below it, confirmed both
analytically and by direct numeric sweep. See `VALIDATED_KNOWLEDGE.md`
V4.

**V5 (confirmed):** how sensitive are V2's headline shared-trigger
recovery-fraction numbers to the sqrt(log2 N) fan-out topology V2
assumed? Very: the same 50 fs base skew gives anywhere from a flat
99.1% recovery forever (an equal-length-by-design optical splitter)
to a total collapse to 0% recovery by N=32 (a non-tree, daisy-chained
topology), with V2's own balanced-tree assumption landing in between
(99.1% to 91.5% over N=2 to 1024). Which regime a real implementation
lands in is now the single biggest open uncertainty in this project's
core claim. See `VALIDATED_KNOWLEDGE.md` V5.

**V6 (confirmed):** does a realistic, non-instantaneous switch edge
change V1's decoherence law or V2's architecture-comparison
conclusion, independent of trigger jitter? No: a zero-jitter control
confirms this structurally (a finite edge reshapes each element's own
envelope, not the relative phase between elements, so it cannot
cause decoherence by itself), and a direct sweep confirms it
numerically -- gain varies only 3% across the full edge-time range at
a representative jitter value, and V2's architecture comparison stays
within 1% of its ideal-edge numbers at a realistically slow switch.
See `VALIDATED_KNOWLEDGE.md` V6.

**V7 (confirmed):** V3 spot-checked one (N=16, 60 deg) operating
point for the delay-line bit-depth threshold -- what is the threshold
in general? A closed form (quantization sigma set equal to the
shared-trigger sigma, solved for bit depth) gives an exact match
against an independent direct search over the actual quantizer at
every one of 63 (N, angle) grid points checked (N=2 to 1024, 5 to 89
deg), including reproducing V3's own point exactly (6 bits). The
threshold grows by about 1 bit per octave of array size and 2-4 bits
across the full steering-angle range; V3's originally-checked 8-bit
design stays sufficient only up to roughly N=64-128 at large steering
angles. See `VALIDATED_KNOWLEDGE.md` V7.

**V8 (confirmed, literature-grounded estimate, not a new simulation):**
could a real splitter/fan-out network exceed V4's 442 fs crossover-
threshold base skew? Yes, plausibly: three cited PCB signal-integrity
figures (a 5-mil differential-pair length-matching rule, a 5 ps DDR3
DQS-to-clock skew budget, and a 1.5 mm FR4 mismatch point at which
10 Gbps performance visibly degrades), converted to an equivalent
base skew, all exceed the threshold by 2x to over 24x -- only the
project's own modeled, equal-length-by-design optical fan-out stays
below it. V4's "no crossover" result is contingent on that specific
(optical) fan-out technology, not a generic property of any possible
shared-trigger implementation. See `VALIDATED_KNOWLEDGE.md` V8.

**V9 (confirmed):** V4's crossover threshold was specific to V2's own
sqrt(log2 N) skew-scaling law -- what does each of H5's alternative
laws' own crossover condition look like? Qualitatively different in
kind, not just in number: `skew_constant` NEVER has a crossover, for
any base skew at all (gain is linear in N with a positive slope for
any finite K); `skew_linear_n` ALWAYS has one, for any nonzero base
skew, at a closed-form N*_crossover = 1 + 1/(2*sqrt(2)*pi*f0*
base_skew) -- 8.5 at V2's own 50 fs value, matching V5's qualitative
"already collapsed by N=32" finding. Both closed forms were confirmed
against an independent numeric sweep. See `VALIDATED_KNOWLEDGE.md`
V9.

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
- `src/thzswo/beam_steering.py` -- element geometry, array-factor
  beam steering, and delay-line quantization -> phase-error modeling.
- `src/thzswo/h3_beam_steering_experiment.py` -- V3's experiment
  script.
- `src/thzswo/crossover_analysis.py` -- analytic crossover-threshold
  derivation plus a direct numeric sweep for V2's shared-trigger
  skew-scaling law.
- `src/thzswo/h4_crossover_experiment.py` -- V4's experiment script.
- `src/thzswo/skew_scaling_sensitivity.py` -- three alternative
  shared-trigger fan-out skew-scaling laws (V2's own sqrt(log2 N),
  plus linear-in-N and constant).
- `src/thzswo/h5_skew_scaling_experiment.py` -- V5's experiment
  script.
- `src/thzswo/h6_finite_edge_experiment.py` -- V6's experiment
  script (reuses `array_coherence.py`'s existing `edge_s` parameter,
  no new physics module needed).
- `src/thzswo/bit_depth_threshold.py` -- analytic and direct-search
  routes to the delay-line bit-depth threshold, as a function of
  array size and max steering angle.
- `src/thzswo/h7_bit_depth_threshold_experiment.py` -- V7's experiment
  script.
- `src/thzswo/splitter_skew_literature_estimate.py` -- V8's
  literature-grounded base-skew estimates for electrical/PCB-based
  fan-out, compared against V4's crossover threshold (no new physics,
  reuses `crossover_analysis.py`).
- `src/thzswo/skew_law_crossover_conditions.py` -- V9's closed-form
  crossover conditions for the `skew_linear_n` and `skew_constant`
  laws (H5), plus a generic numeric-sweep cross-check route.
- `src/thzswo/h9_skew_law_crossover_experiment.py` -- V9's experiment
  script.
- `tests/` -- regression tests for all physics modules, including
  the independent Monte Carlo phasor-sum cross-check of the
  closed-form formula, the direct/closed-form quantization
  cross-check, the analytic/numeric crossover-threshold cross-check,
  the analytic/numeric bit-depth-threshold cross-check, the
  literature-estimate-vs-threshold checks for V8, and the
  analytic/numeric skew-law-crossover cross-checks for V9.
- Research-state files: `RESEARCH_OBJECTIVE.md`, `HYPOTHESES.md`,
  `VALIDATED_KNOWLEDGE.md`, `FAILED_EXPERIMENTS.md`,
  `METHODOLOGY.md`, `EXPERIMENT_BACKLOG.md`, `CHANGELOG.md`.

## Running things

```
cd thz-swo-array
/usr/bin/python3 tests/test_swo_element.py
/usr/bin/python3 tests/test_array_coherence.py
/usr/bin/python3 tests/test_beam_steering.py
/usr/bin/python3 tests/test_crossover_analysis.py
PYTHONPATH=src /usr/bin/python3 -m thzswo.jitter_budget_experiment
PYTHONPATH=src /usr/bin/python3 -m thzswo.h3_beam_steering_experiment
PYTHONPATH=src /usr/bin/python3 -m thzswo.h4_crossover_experiment
/usr/bin/python3 tests/test_skew_scaling_sensitivity.py
PYTHONPATH=src /usr/bin/python3 -m thzswo.h5_skew_scaling_experiment
/usr/bin/python3 tests/test_finite_edge_sensitivity.py
PYTHONPATH=src /usr/bin/python3 -m thzswo.h6_finite_edge_experiment
/usr/bin/python3 tests/test_bit_depth_threshold.py
PYTHONPATH=src /usr/bin/python3 -m thzswo.h7_bit_depth_threshold_experiment
/usr/bin/python3 tests/test_splitter_skew_literature_estimate.py
PYTHONPATH=src /usr/bin/python3 -m thzswo.splitter_skew_literature_estimate
/usr/bin/python3 tests/test_skew_law_crossover_conditions.py
PYTHONPATH=src /usr/bin/python3 -m thzswo.h9_skew_law_crossover_experiment
```

No external dependencies beyond `numpy`.
