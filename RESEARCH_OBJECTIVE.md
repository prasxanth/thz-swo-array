# Research Objective

## Source

Opportunity #2 from `../Baum_Notes_Breakthrough_Opportunities.md`:
**Single-trigger, coherent switched-oscillator (SWO) THz arrays** --
a "THz flashlight" for 6G bursts and THz radar. Ranked overall score
4.3/5 (second-highest of the ten opportunities), rooted in Baum's
planar switched-oscillator work (SSN 532, 535, 539, 542, 549, 551,
554), the THz-flashlight memos (THZM 1-6), and switch-jitter
correlation measurement (SwN 34, SSN 540).

## What Baum established (prior art, not novel here)

- A planar switched oscillator (SWO) driving a dipole, zig-zag, or
  meander radiating element delivers tens of watts per element at
  around 100 V (SSN 532, 539).
- Arrays of such elements exist (SSN 542); the SWO itself can be
  extended into line sources with mode-suppressing slots (SSN 551,
  THZM 1).
- Empirical design laws relate Q and center frequency f0 to substrate
  height and switch geometry (THZM 5-6); energy maximization is
  covered in SSN 554, skin-loss in SSN 535/THZM 4.
- Useful atmospheric transmission windows exist at 0.205, 0.30, and
  0.405 THz (THZM 2); beam expansion via telescope optics (SSN 549);
  a rectifying downconversion receiver for THz bursts (CESDN 67).
- Baum explicitly identified the key limiting factor for *array*
  operation: inter-element switch timing jitter destroys coherent
  combining, and developed a correlation-based method to measure that
  jitter spread (SwN 34, SSN 540) -- but did not solve the
  architectural problem of reducing the jitter itself.

## The research question (the engineering delta)

Baum's own planar SWO elements and his jitter-measurement technique
are prior art. The leap this project investigates: if every element
in an SWO array is triggered independently (its own switch, its own
timing uncertainty), the array's coherent gain degrades sharply with
element count once jitter exceeds a small fraction of the radiated
period -- a known decoherence effect, not itself novel. The
genuinely open, falsifiable question is whether **distributing a
single shared trigger pulse** to every element (rather than
triggering each independently) reduces the *effective* inter-element
timing jitter enough to recover most of the ideal coherent gain, and
by how much, as a function of array size and the trigger-distribution
network's own residual skew.

Secondary questions, building on the same physics, in priority order:
1. Does per-element switch timing jitter degrade an SWO array's
   coherent radiated power according to the standard array-theory
   decoherence law (coherent gain falling below the ideal N^2 scaling
   as timing-jitter-induced phase error grows), in a from-scratch
   simulation of gated-resonator elements combined into an array?
2. How much does a single-shared-trigger architecture (common trigger
   line, with only small, geometry-driven path-length skew between
   elements) reduce effective jitter, and therefore improve array
   gain, relative to independently triggered elements (each with its
   own switch/laser timing jitter)?
3. Does phase-programmable per-row trigger delay (an on-chip or
   tapered-line delay, not a THz-frequency phase shifter) let the
   array steer its beam, and how does steering angle interact with
   the jitter/coherence budget from question 2?
4. Is there a crossover array size beyond which adding more elements,
   at a given jitter budget, stops helping (or actively hurts) total
   coherent output -- the practical ceiling on "just add more
   elements" for a real jitter budget?

## Scope and limits, stated up front

This is a **from-scratch numerical simulation project**, following
the same protocol as the sibling projects `../sem-ai/`,
`../tva-antenna/`, and `../em-implosion-theranostic/`: no commercial
EM solver, no physical hardware, no fabricated switched-oscillator
array. The deliverable is quantified, tested claims about a
*reduced-order model* of SWO element radiation (each element modeled
as a gated/damped resonator per THZM's own Q/f0 framework, the same
mechanism already validated in `../tva-antenna/`) combined into an
array via standard array-factor summation with injected per-element
timing jitter -- not a validated hardware or fabrication result. Any
claim about actual array gain, switch jitter achievable in silicon,
or THz link performance is a simulation-only claim; the project makes
no claim about build-ready switch jitter numbers, which are an
empirical property of real GaN/SiC/photoconductive devices not
modeled here.

The physics will be built bottom-up and validated against known
closed-form benchmarks before anything is trusted:
- Each element's own radiated waveform (a gated damped-sinusoid
  burst, the identical mechanism validated in
  `../tva-antenna/src/tva/gated_resonator.py`) is reused, not
  re-derived, since that single-element physics is already a
  confirmed result of a sibling project.
- Array combining (far-field summation with per-element timing
  offsets) will be validated against the textbook N-element array
  factor for zero jitter (coherent power scaling as N^2) before any
  jitter is injected.
- The jitter-induced decoherence law will be validated against the
  standard closed-form result for the expected array factor under
  random phase error (phase variance directly reducing coherent gain
  by a known factor) before being used to compare trigger
  architectures.
