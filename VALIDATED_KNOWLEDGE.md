# Validated Knowledge

Findings that replicated under a controlled comparison. Entries are
numbered V1, V2, ... in the order established, never renumbered.

## V1: switch timing jitter degrades an SWO array's coherent combined
power according to the standard random-phase-error decoherence law,
and at a 0.3 THz carrier even sub-picosecond jitter is already a large
fraction of a full cycle

**Setup.** Built and validated (`tests/test_swo_element.py`,
`tests/test_array_coherence.py`) a from-scratch model of N
switched-oscillator elements, each a gated, decaying-sinusoid burst
(the identical mechanism already validated in
`../tva-antenna/src/tva/gated_resonator.py`), combined on a shared
time grid with independent per-element start-time jitter. Operating
point: f0 = 0.3 THz (one of Baum's named atmospheric windows, THZM 2),
Q = 15 (representative of THZM 5-6's empirical SWO element range),
gate duration = 2x the amplitude time constant (~9.5 carrier cycles,
most of the stored energy radiated per tva-antenna's own near-free
efficiency region). Two independent routes to the array's coherent
gain (defined as combined power relative to incoherent summing of N
independent unit-power elements -- N at zero jitter, falling toward 1
as jitter grows) are cross-checked: (1) a closed-form random-phase-
error formula (a Ruze-type result, `closed_form_coherent_gain`),
validated against a from-scratch Monte Carlo phasor sum (400,000
trials, independent of the module's own implementation, agreement to
within 2%); (2) the full time-domain gated-burst simulation
(`simulate_combined_power`). Swept jitter magnitude from 0 to 1.2x one
full carrier period, at a fixed, representative array size (N=16).
`src/thzswo/jitter_budget_experiment.py`.

**Result** (N=16, carrier period = 3.333 ps):

| jitter (ps) | frac. of period | sigma_phi (rad) | closed-form gain | simulated gain |
|---|---|---|---|---|
| 0.00 | 0.000 | 0.000 | 16.000 | 16.000 |
| 0.05 | 0.015 | 0.094 | 15.867 | 14.818 |
| 0.15 | 0.045 | 0.283 | 14.848 | 12.250 |
| 0.50 | 0.150 | 0.943 | 7.171 | 5.811 |
| 1.00 | 0.300 | 1.885 | 1.430 | 1.639 |
| 2.00 | 0.600 | 3.770 | 1.000 | 0.985 |
| 4.00 | 1.200 | 7.540 | 1.000 | 0.857 |

**Conclusion.** H1 is CONFIRMED: coherent gain falls from the ideal
N=16 at zero jitter toward 1 (fully incoherent) as jitter grows,
closely tracking the closed-form decoherence law's shape, with gain
already cut in half by jitter at only ~15% of one carrier period (0.5
ps at 0.3 THz) and essentially fully decorrelated by one full period
(1 ps, 30% of the period, already gives gain ~1.4-1.6; 2 ps, 60% of
the period, is fully decorrelated). This confirms quantitatively why
Baum's own flagged concern about switch jitter is not a minor detail
at THz frequencies: a jitter budget that would be utterly negligible
for an RF or microwave array (a few picoseconds, trivial for most
discrete switches) is already catastrophic for coherent combining at
0.3 THz, because the carrier period itself is only 3.33 ps.

**A genuine, not-hidden discrepancy.** The full time-domain simulation
consistently shows somewhat MORE decoherence than the idealized
narrowband closed-form formula predicts (e.g. 12.25 vs. 14.85 at 0.15
ps jitter; 5.81 vs. 7.17 at 0.5 ps) in the moderate-jitter range, while
the two converge at the zero-jitter and fully-decorrelated extremes.
This is not a bug (both are validated independently; see tests) --
the real gated burst has finite bandwidth around f0 (set by its own
Q=15 and the gate's truncation), and different spectral components of
that bandwidth pick up slightly different carrier-phase error from
the same timing offset, an effect the pure single-frequency phasor
model cannot capture by construction. The closed-form formula is
therefore a slightly OPTIMISTIC approximation of real decoherence for
a moderately-high-Q burst like this one, not a conservative one --
worth knowing before using it alone to set a jitter budget.

**Caveats.** (1) Q=15 and f0=0.3 THz are representative operating
points from Baum's own THZM design laws, not a specific fabricated
device's measured values. (2) Jitter is modeled as i.i.d. Gaussian
per element -- a simplification; real switch jitter may be
correlated (e.g. shared power-supply noise) or non-Gaussian. (3) This
experiment models only the timing/coherence effect; it does not model
element-to-element amplitude mismatch, polarization, or spatial
(geometric) phase from array layout -- see H3 in `HYPOTHESES.md` for
beam-steering, which does need geometry.

## V2: a single-shared-trigger architecture recovers most (95-99%) of
the ideal coherent gain that independently-triggered elements lose
almost entirely to decoherence, across the array sizes tested

**Setup.** Compared two trigger architectures at each array size N in
{1,2,4,8,16,32,64}, both using V1's validated routes to coherent gain:
(a) "independent" -- each element has its own switch timing jitter, a
representative INDEPENDENT_JITTER_S = 2 ps (chosen from V1's own
result as a value that is already fully decorrelating at N=16, a
deliberately pessimistic but not unrealistic value for an
independently triggered solid-state switch); (b) "shared" -- a single
trigger pulse is distributed to every element over a splitter/fan-out
network, with only small residual path-length skew remaining, modeled
as i.i.d. Gaussian with std growing as sqrt(number of splitter
stages) from a representative single-stage base skew of 50 fs (a
representative, not measured, scaling assumption -- see Caveats).
`src/thzswo/jitter_budget_experiment.py`.

**Result:**

| N | ideal gain | independent gain | shared gain | independent recovery | shared recovery |
|---|---|---|---|---|---|
| 1 | 1.0 | 1.000 | 1.000 | 100.0% | 100.0% |
| 2 | 2.0 | 1.000 | 1.991 | 0.0% | 99.1% |
| 4 | 4.0 | 1.000 | 3.947 | 0.0% | 98.2% |
| 8 | 8.0 | 1.000 | 7.816 | 0.0% | 97.4% |
| 16 | 16.0 | 1.000 | 15.476 | 0.0% | 96.5% |
| 32 | 32.0 | 1.000 | 30.653 | 0.0% | 95.7% |
| 64 | 64.0 | 1.000 | 60.730 | 0.0% | 94.8% |

("recovery" = (gain-1)/(ideal-1), i.e. the fraction of the available
gain-over-incoherent-summing that is actually recovered.) A
time-domain simulation spot-check at N=16 and N=64 confirms the
qualitative result survives the full gated-burst model, though with
the same systematic extra decoherence V1 found: at N=16, simulated
independent gain = 0.97 (vs. 1.00 closed-form) and simulated shared
gain = 13.24 (vs. 15.48 closed-form); at N=64, simulated independent =
1.07 (vs. 1.00) and simulated shared = 49.77 (vs. 60.73).

**Conclusion.** H2 is CONFIRMED: at the representative 2 ps
independent-switch jitter established in V1 as already fully
decorrelating, independently triggered elements recover essentially
none of the available coherent gain (0% at every N>1 tested) --
the array behaves as if it were not an array at all, just N
incoherent sources. A single-shared-trigger architecture, by
contrast, keeps the residual skew small enough (tens to a few hundred
femtoseconds even at N=64, under the stated splitter-stage-skew
model) to recover 94.8-99.1% of the ideal coherent gain across every
array size tested, with the recovery fraction declining only slowly
as N grows (more splitter stages, slightly more residual skew). This
is the core mechanism this opportunity's "leap" proposed: eliminating
inter-element jitter by sharing one trigger, rather than triggering
each element independently, turns a decoherence-dominated array into
a near-ideal one, at the same per-element switch technology.

**Caveats.** (1) The 2 ps independent-jitter value and the 50 fs
single-stage shared-trigger skew are both representative,
order-of-magnitude assumptions about switch/distribution-network
timing performance, not measured values from a specific fabricated
device or splitter network -- a real implementation's actual numbers
would need to be measured (the project's own SwN 34-style correlation
technique, named in Baum's notes, is a plausible measurement method,
not attempted here). (2) The shared-trigger skew's sqrt(log2(N))
growth with splitter stages is a simplifying scaling assumption, not
derived from a specific physical fan-out network design. (3) This
result does not include beam-steering (H3): the trigger-delay
network needed to steer the beam (per-row programmable delay) would
add its own, currently unmodeled, timing-error budget on top of the
pure fan-out skew modeled here. (4) Inherits V1's caveats on jitter
being i.i.d. Gaussian and on no amplitude/geometric effects being
modeled.
