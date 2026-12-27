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

## V3: finite delay-line bit depth turns beam steering into an extra,
angle-dependent source of decoherence, but a representative 8-bit
delay line already makes that effect negligible next to H2's
shared-trigger jitter floor

**Setup.** Added element geometry (a linear array, lambda0/2 spacing
at f0 = 0.3 THz, avoiding grating lobes at any steering angle) and a
far-field array-factor model (`src/thzswo/beam_steering.py`) on top of
V1/V2's timing-only model. Steering to angle theta needs element n to
fire with delay tau_n(theta) = n*d*sin(theta)/c; a real delay line
generating that command has finite resolution, modeled as an n_bits
uniform quantizer spanning [0, tau_max(theta)] -- so the quantization
step (LSB) grows with both the steering angle and the array's physical
size, exactly the mechanism H3 asked about. Two independent routes to
the steered-direction coherent gain are cross-checked
(`tests/test_beam_steering.py`): (1) `predicted_gain_from_quantization`
-- treat the LSB's uniform rounding error as a phase-error std and
reuse V1's validated closed-form Ruze gain formula; (2)
`direct_quantized_gain` -- build the actual quantized per-element
phasors and sum them directly, with no reuse of the closed-form.
Swept steering angle (0-60 deg) at a fixed, representative array size
(N=16) and delay-line depth (8 bits), and separately swept bit depth
(4-12) at a fixed 45 deg steering angle, both against H2's own
shared-trigger jitter floor at N=16 (sigma = 0.189 rad, from
`shared_trigger_skew_std_s`). `src/thzswo/h3_beam_steering_experiment.py`.

**Result** (N=16, f0=0.3 THz, spacing=lambda0/2):

Steering-angle sweep (8-bit delay line; "ideal" = perfect, unquantized
steering gain of N=16):

| angle (deg) | max delay (ps) | LSB (fs) | sigma_quant (rad) | quant-only gain | +shared-jitter gain |
|---|---|---|---|---|---|
| 0 | 0.000 | 0.00 | 0.000 | 16.000 | 15.476 |
| 5 | 2.179 | 8.5 | 0.005 | 16.000 | 15.476 |
| 15 | 6.470 | 25.4 | 0.014 | 15.997 | 15.474 |
| 30 | 12.50 | 49.0 | 0.027 | 15.989 | 15.466 |
| 45 | 17.68 | 69.3 | 0.038 | 15.979 | 15.456 |
| 60 | 21.65 | 84.9 | 0.046 | 15.968 | 15.446 |

Bit-depth sweep (steer = 45 deg, shared-trigger sigma = 0.189 rad held
fixed):

| bits | LSB (fs) | sigma_quant (rad) | combined gain |
|---|---|---|---|
| 4 | 1179 | 0.641 | 10.595 |
| 6 | 281 | 0.153 | 15.143 |
| 8 | 69 | 0.038 | 15.456 |
| 10 | 17 | 0.009 | 15.475 |
| 12 | 4 | 0.002 | 15.476 |

The direct (deterministic array-factor) route agrees with the
closed-form prediction to within the expected quantization-fringe
scatter (within 25% averaged over nearby angles, per the cross-check
test; both routes show the same qualitative trend).

**Conclusion.** H3 is CONFIRMED on both halves: (a) per-element
programmable trigger delay does steer the beam -- perfect (unquantized)
delays give the full ideal gain of N in the commanded direction at
every angle tested, confirming the basic steering mechanism; (b)
steering angle DOES interact with the jitter/coherence budget, through
delay-line quantization, exactly as H3 asked -- but at a representative
8-bit delay line, that interaction is small (16.000 to 15.968 across
the full 0-60 deg sweep, a 0.2% loss) and already negligible next to
H2's own shared-trigger jitter floor (15.476 at zero steering). The
bit-depth sweep shows why: quantization only becomes the dominant
decoherence source, outweighing the jitter floor, below about 6 bits
(sigma_quant exceeds sigma_shared at 4 bits, giving a visible 10.595
vs. 15.143+ drop); 8 bits and above make quantization essentially free.
So for this operating point, the practical design implication is that
beam steering does not meaningfully worsen the array's existing
coherence budget once the delay line clears a modest (~8-bit)
resolution floor -- the dominant decoherence source stays H2's
trigger-distribution jitter, not steering.

**Caveats.** (1) True-time-delay steering is assumed (not phase-only),
appropriate for this project's short, wideband SWO bursts; a
phase-only shifter would behave differently across the pulse's own
bandwidth and was not modeled. (2) The quantization error is treated
as if it behaves like a random phase error (the standard DSP
approximation for a quantizer whose input isn't an exact multiple of
the LSB); it is actually deterministic per angle, which is why the
direct/closed-form cross-check needed to average over nearby angles
rather than compare single values directly. (3) The delay line's bit
depth (8, swept 4-12) and shared-trigger jitter floor (reused from H2)
are both representative, not measured or tied to a specific fabricated
delay-line design. (4) Only a linear array geometry was modeled (no
2-D/planar array, no mutual coupling between elements, no element
pattern -- only ideal isotropic-radiator array-factor combining).

## V4: under V2's own shared-trigger skew-scaling law, there is no
crossover array size at the modeled operating point -- net coherent
gain grows without bound as N grows -- but a crossover exists, and is
precisely characterized, above a derived base-skew threshold

**Setup.** H4 asked whether V2's shared-trigger recovery fraction,
which declines slowly with N (99.1% at N=2 to 94.8% at N=64), ever
turns into an actual net-gain decline at larger N. Substituting V2's
skew-scaling law (sigma_time(N) = base_skew * sqrt(log2(N))) into V1's
closed-form Ruze gain formula gives net gain as a function of N alone,
which was solved analytically (`src/thzswo/crossover_analysis.py`):
writing K = 2*pi*f0*base_skew, the large-N behavior is a power law,
gain(N) ~ N**(1 - K**2/ln(2)) -- positive exponent means unbounded
growth (no crossover ever); negative exponent means gain eventually
falls back toward 1 (a genuine crossover exists). This gives a closed-
form threshold base skew, sqrt(ln(2))/(2*pi*f0), at which the exponent
is exactly zero. Two independent routes are cross-checked
(`tests/test_crossover_analysis.py`): (1) the analytic exponent
formula itself; (2) a direct numeric sweep of the same closed-form Ruze
formula across N from 1 to 2**40 at a chosen base skew, checking
whether gain ever actually decreases. `src/thzswo/h4_crossover_experiment.py`.

**Result** (f0 = 0.3 THz; V2's actual modeled base skew = 50 fs;
derived threshold = 442 fs, i.e. 8.8x the modeled value):

Net gain at the actual modeled base skew (50 fs), N swept to 2**40:

| N | net gain |
|---|---|
| 1 | 1.00 |
| 16 | 15.48 |
| 4,096 | 3,682 |
| 1.05e6 | 8.78e5 |
| 2.68e8 | 2.09e8 |
| 1.10e12 | 7.71e11 |

No decrease anywhere in this range -- gain keeps growing, sublinearly
(power-law exponent 0.987, barely below 1), all the way to N=2**40.

Threshold demonstration (hypothetical base skew values, same N range):

| base skew | power-law exponent | crossover found? | gain at N=2**40 |
|---|---|---|---|
| 221 fs (0.5x threshold) | +0.750 | no | 1.07e9 (still growing) |
| 442 fs (at threshold) | 0.000 | no | 2.00 (asymptotes to 2, never decreases) |
| 884 fs (2x threshold) | -3.000 | **yes**, first decrease at N=256 | 1.00 (falls back to incoherent) |

**Conclusion.** H4 is REFUTED exactly as stated for this project's
actual modeled parameters: there is no crossover array size at the 50
fs shared-trigger base skew V2 used -- adding elements never stops
helping net coherent gain, even at array sizes far beyond anything
physically buildable (2**40). But the underlying question -- does a
crossover exist at all, under this skew-scaling law -- is answered
precisely, not just for this one operating point: a crossover exists
if and only if the single-stage base skew exceeds
sqrt(ln(2))/(2*pi*f0) (442 fs at 0.3 THz), and the direct numeric
sweep confirms the analytic threshold exactly (no crossover below it
out to N=2**40 in every case checked, a crossover appearing almost
immediately -- by N=256 -- once just 2x above it). The practical
reading: V2's modeled splitter-network design has a safety margin of
almost an order of magnitude (8.8x) before a crossover would become a
real concern, so growing the array further is not, by itself, a risk
to coherent gain under this architecture -- what would make it a risk
is the fan-out network's actual single-stage skew turning out to be
nearly an order of magnitude worse than modeled, not simply building a
larger array.

**Caveats.** (1) Inherits V2's caveat that the sqrt(log2(N))
skew-scaling law itself is a modeling choice, not derived from a
specific physical fan-out design (backlog item 5); a different scaling
law would give a different (or no) threshold condition entirely -- this
result characterizes the law tested, not fan-out networks in general.
(2) The closed-form route only; no time-domain simulation spot-check
was run at these extreme N values (the gated-burst simulation's cost
scales with N and was not designed for N in the billions). (3) "Net
coherent gain growing without bound" is a statement about this
idealized model only -- it ignores every other engineering constraint
(power budget, physical array size, heat, cost) that would stop anyone
from actually building an N=2**40 array; the finding is about the
coherence mathematics in isolation, not a claim that bigger is better
without limit in practice.

## V5: V2's headline shared-trigger recovery-fraction numbers are
highly sensitive to the assumed skew-scaling law -- the same 50 fs
base skew gives anywhere from a near-flat 99.1% recovery forever to a
total collapse to 0% recovery by N=32, depending on the fan-out
topology assumed

**Setup.** V2 modeled the shared-trigger splitter network's residual
skew as `sigma(N) = base_skew * sqrt(log2(N))` -- independent
per-stage terms combining in quadrature across a balanced binary-tree
splitter. This is one physically plausible topology, not derived from
a specific fan-out design (flagged as a caveat in V2 itself). Added
two alternative scaling laws spanning the range backlog item 5 named
(`src/thzswo/skew_scaling_sensitivity.py`): (1) `skew_linear_n` --
skew grows linearly with the number of elements, a pessimistic stand-
in for a non-tree distribution topology (e.g. a daisy-chained bus)
where each added element contributes its own independent skew term
directly, undamped by tree depth; (2) `skew_constant` -- skew does
not grow with N at all, an optimistic stand-in for an optical/
photonic splitter built with equal-length-by-design waveguide paths,
where the residual skew is a fixed fabrication-tolerance term. All
three laws coincide at N=2 by construction (the regression tests
confirm this and reproduce V2's own N=16/N=64 numbers exactly under
`skew_sqrt_log2`, as a check that this module's reimplementation
matches V2's). `src/thzswo/h5_skew_scaling_experiment.py`.

**Result** (f0 = 0.3 THz, base skew = 50 fs, same value V2 used):

| N | sqrt_log2 (V2) recovery | linear_n recovery | constant recovery |
|---|---|---|---|
| 2 | 99.1% | 99.1% | 99.1% |
| 4 | 98.2% | 92.3% | 99.1% |
| 8 | 97.4% | 64.7% | 99.1% |
| 16 | 96.5% | 13.6% | 99.1% |
| 32 | 95.7% | 0.0% | 99.1% |
| 64 | 94.8% | 0.0% | 99.1% |
| 256 | 93.1% | 0.0% | 99.1% |
| 1024 | 91.5% | 0.0% | 99.1% |

**Conclusion.** H5 is CONFIRMED: V2's headline numbers are not robust
to the fan-out topology assumption, and the three laws tell
qualitatively different stories about how this architecture scales.
Under the `constant` law, recovery never degrades at all past N=2 --
it sits exactly at 99.1% at every array size tested, because a fixed
skew that does not grow with N imposes a fixed, N-independent phase
penalty (this is also an analytic certainty, not just a numeric
coincidence: the regression tests confirm recovery fraction under
`skew_constant` is identical to machine precision across N). Under
the `linear_n` law, by contrast, the architecture collapses completely
by N=32 -- recovery falls from 99.1% at N=2 to 13.6% at N=16 to
exactly 0% by N=32, because undamped per-element skew terms blow past
the fully-decorrelating phase error (V1's finding) almost immediately
as N grows. V2's own `sqrt_log2` law sits in between, declining slowly
(99.1% to 91.5% over the same N=2 to 1024 range) -- the headline
"94.8-99.1% recovery" claim is specifically a consequence of assuming
a balanced-tree fan-out, not a property of the shared-trigger
architecture in general. The practical implication: which of these
three regimes a real implementation lands in is now the single
biggest open uncertainty in this project's core claim, dwarfing the
sensitivity of any other modeled parameter checked so far (V1's
jitter value, V3's bit depth, V4's crossover margin) -- the fan-out
network's actual physical topology is worth more design attention
than any other single choice in this architecture.

**Caveats.** (1) `linear_n` and `constant` are deliberately chosen as
bracketing cases (a clearly pessimistic non-tree topology and a
clearly optimistic equal-length-by-design one), not measured or
derived from a specific fan-out design -- the real answer for any
built system lies somewhere in this range, not necessarily close to
either bracket or to V2's own sqrt_log2 middle ground. (2) All three
laws share the same base_skew_s = 50 fs single-stage/fixed value,
itself only a representative assumption (V2's own caveat). (3) This
result is purely about the skew-scaling law's functional form; it
does not model why a real fan-out network would follow one law over
another (trace material, length-matching precision, temperature
drift, etc.) -- that physical justification is exactly what backlog
item 8 asks about next.

## V6: a realistic, non-instantaneous switch edge does not materially
change either V1's decoherence law or V2's architecture-comparison
conclusion, independent of trigger timing jitter

**Setup.** V1 and V2's time-domain simulation spot-checks both used
an idealized, instantaneous gate edge. `element_waveform`'s `edge_s`
parameter already supports a raised-cosine taper on the gate's
closing edge -- the same mechanism tva-antenna's own V4 used to check
finite switch speed there. Swept edge time as a fraction of the gate
duration (0 to 1.0, tva-antenna's own V4 range) at three checks
(`src/thzswo/h6_finite_edge_experiment.py`, `tests/test_finite_edge_sensitivity.py`):
(1) a zero-jitter control, where every element fires in perfect sync
regardless of its own envelope shape, so a finite edge should not
change the ideal gain of N at all -- this is also an exact,
deterministic check (`simulate_combined_power`'s jitter draw is
identically zero at zero jitter, no Monte Carlo noise to average
over); (2) an edge-time sweep at a fixed, representative jitter value
(0.5 ps, V1's own "half gain" region, chosen as the most sensitive
point to perturb) and array size (N=16); (3) a rerun of V2's
independent-vs-shared architecture comparison at a representative
nonzero edge (edge/gate = 0.25) at N=16 and N=64.

**Result:**

Zero-jitter control (N=16, every edge fraction gives exactly 16.0000,
to the precision shown -- confirmed exactly, not approximately):

| edge/gate | gain |
|---|---|
| 0.00 | 16.0000 |
| 0.10 | 16.0000 |
| 0.25 | 16.0000 |
| 0.50 | 16.0000 |
| 1.00 | 16.0000 |

Edge sweep at fixed jitter = 0.5 ps, N=16:

| edge/gate | gain |
|---|---|
| 0.00 (ideal) | 5.8247 |
| 0.10 | 5.8502 |
| 0.25 | 5.8106 |
| 0.50 | 5.9769 |
| 1.00 | 5.7999 |

Architecture comparison at edge/gate = 0.25:

| N | indep (ideal edge) | indep (edge=0.25) | shared (ideal edge) | shared (edge=0.25) |
|---|---|---|---|---|
| 16 | 0.9634 | 0.9843 | 13.2425 | 13.2236 |
| 64 | 1.0467 | 1.0542 | 49.9069 | 49.7739 |

**Conclusion.** H6 is CONFIRMED: switch rise time, independent of
trigger jitter, does not materially change either conclusion. The
zero-jitter control confirms this is not a coincidence of the
particular jitter value tested but a structural property of the
model: a finite edge reshapes each element's own envelope uniformly,
it does not touch the relative phase between elements, so it cannot
by itself cause decoherence. At the representative 0.5 ps jitter
value, gain varies only from 5.80 to 5.98 across the full 0 to
1.0 edge/gate range (a 3% spread, within Monte Carlo noise at the
400-trial sample size used) -- no trend toward either more or less
decoherence as the edge slows down. The architecture-comparison
rerun confirms the same conclusion at V2's own representative
operating points: independent triggering still recovers essentially
nothing (0.96-1.05, same as the ideal-edge case) and shared
triggering still recovers the large majority of ideal gain
(13.22-49.77, within 1% of the ideal-edge values) at a realistically
slow, non-instantaneous switch. This mirrors tva-antenna's own V4
finding in a different physical system: coherent-combining
conclusions driven by \emph{relative timing} between elements do not
depend on how fast any one element's own switch happens to be, as
long as the relevant timing reference (the jitter or skew) is what
actually varies between elements.

**Caveats.** (1) Only the gate's closing edge was modeled (a taper on
how the burst turns off); no corresponding finite turn-on time was
modeled, since `start_time_s` already represents the trigger-jitter
mechanism this project studies, and an instantaneous turn-on is the
simpler, more conservative assumption there. (2) The specific jitter
value (0.5 ps) and array size (N=16) tested in the edge sweep were
chosen as the most sensitive representative point, not exhaustively
swept across every (jitter, N) combination V1/V2 checked -- a
systematic 2-D sweep is not expected to change this qualitative
conclusion given the zero-jitter control's structural argument, but
was not run. (3) Inherits V1/V2's caveats on i.i.d. Gaussian jitter
and no amplitude/geometric effects being modeled.

## V7: the delay-line bit-depth threshold (quantization sigma crossing
the shared-trigger jitter sigma) follows a closed form in array size N
and max steering angle, confirmed against V3's spot-checked operating
point

**Setup.** V3 checked a single (N=16, steer=60 deg) operating point
and found 8 bits negligible, 4-6 bits clearly insufficient, relative
to H2's shared-trigger jitter floor. Backlog item 7 asked for the
actual threshold as a function of N and max steering angle, not just
that one point. Derived a closed form
(`src/thzswo/bit_depth_threshold.py::threshold_bits_analytic`): setting
beam_steering.py's quantization phase-error std equal to the
shared-trigger phase-error std and solving for bit depth (the shared
2*pi*f0 factors cancel) gives

    span(N, theta) = (N-1) * spacing * sin(theta) / c
    LSB_threshold = base_skew * sqrt(12 * log2(N))
    n_bits_threshold = log2(1 + span / LSB_threshold)

Cross-checked against an independent direct integer search over
`beam_steering.py`'s own quantizer (`threshold_bits_numeric`: the
smallest integer bit depth whose actual quantization sigma is <= the
shared-trigger sigma), with no reuse of the closed form, at every
combination of N in {2,4,...,1024} and steering angle in
{5,15,30,45,60,75,89} deg (`src/thzswo/h7_bit_depth_threshold_experiment.py`,
`tests/test_bit_depth_threshold.py`, 9 tests covering both routes plus
edge cases).

**Result.** `ceil(analytic) == numeric` at all 63 grid points checked
(9 array sizes x 7 angles) -- the two independent routes agree
exactly, not just in trend. At V3's own operating point (N=16, 60 deg)
the threshold is exactly 6 bits, landing precisely inside the range V3
characterized qualitatively ("4-6 bits insufficient, 8 bits
negligible"). Representative grid values (bits = smallest integer bit
depth at which quantization no longer dominates the shared-trigger
floor):

| N | 5 deg | 30 deg | 60 deg | 89 deg |
|---|---|---|---|---|
| 16 | 3 | 6 | 6 | 7 |
| 64 | 5 | 7 | 8 | 8 |
| 256 | 7 | 9 | 10 | 10 |
| 1024 | 9 | 11 | 12 | 12 |

The threshold grows by about 1 bit per octave of N at fixed angle
(span grows linearly with N while the shared-trigger floor it is
compared against grows only as sqrt(log2 N), so the ratio -- and
hence the required bits -- grows close to linearly in log2(N)), and
by 2-4 bits across the full 5-89 deg sweep at fixed N (steering
further increases the commanded-delay span, and therefore the
quantization LSB, roughly in proportion to sin(theta)). A practical
delay line sized for the worst case in this project's checked range
(N up to 1024, steering to within a few degrees of end-fire) needs on
the order of 12-13 bits to keep quantization subdominant to the
shared-trigger jitter floor; V3's originally-checked 8-bit design is
sufficient only up to roughly N=64-128 at large steering angles, and
needs more bits beyond that.

**Conclusion.** H7 is CONFIRMED. The bit-depth threshold V3 spot-
checked at one operating point is not a fixed number -- it scales
with both array size and steering angle in a way fully captured by a
simple closed form, independently confirmed by direct search over the
actual quantizer. This threshold is specific to V2's own
sqrt(log2(N)) shared-trigger skew-scaling assumption: since the
alternative topologies H5 identified change how the shared-trigger
floor itself scales with N, they would also change where this
quantization threshold falls (see backlog items 8-9, which take up
the skew-scaling-law question directly).

**Caveats.** (1) Inherits V3's caveat that true-time-delay steering
(not phase-only) is assumed, appropriate for this project's wideband
short pulses. (2) Inherits V2's caveat that the sqrt(log2 N)
shared-trigger skew law is a representative, not measured, scaling
assumption -- this threshold would shift under the alternative laws
H5 introduced (see backlog items 8-9). (3) The grid swept N up to
1024 and angles up to 89 deg; the closed form itself has no such
bound (it is a direct algebraic solve, not a fitted or interpolated
relation), so extrapolation beyond the swept range is expected to
remain valid, but was not separately spot-checked.

## V8: an ordinary, lossy electrical trace-based fan-out network
plausibly exceeds V4's 442 fs crossover-threshold base skew by one to
two orders of magnitude; the equal-length-by-design optical case
stays well below it

**Setup.** This is a literature-grounded order-of-magnitude check,
not a new simulation -- consistent with this project's stated scope
(no hardware, no commercial EM solver). V4 found the project's own
modeled 50 fs single-stage base skew sits 8.8x below the 442 fs
crossover threshold, but that 50 fs figure was always flagged as
representative of an equal-length-by-design optical/photonic
splitter specifically (V2's caveats), not of every possible fan-out
technology. Backlog item 8 asked whether a *different*, physically
ordinary splitter design -- specifically the lossy electrical
trace/PCB-based distribution it names -- could plausibly land above
that threshold instead.

Pulled three cited figures from standard PCB signal-integrity
references and converted each to an equivalent single-stage base
skew via path-length / propagation-velocity (the same length/velocity
relation V3 uses for the array's own element geometry), using FR4
stripline's slower, more conservative propagation velocity
(~1.4e8 m/s, ~180 ps/inch) throughout
(`src/thzswo/splitter_skew_literature_estimate.py`,
`tests/test_splitter_skew_literature_estimate.py`, 5 tests):

1. Microchip's SerDes layout guidance: <5 mil intra-differential-pair
   length-matching rule of thumb.
2. Intel's DDR3 memory-interface guideline: 5 ps DQS-to-clock skew
   budget (quoted directly as a timing figure).
3. A representative 1.5 mm FR4 length mismatch, cited by multiple
   signal-integrity sources as the point at which 10 Gbps performance
   visibly degrades.

**Result.**

| estimate | skew | x threshold | verdict |
|---|---|---|---|
| PCB 5-mil differential-pair rule | 907 fs | 2.05x | EXCEEDS |
| DDR3 DQS-to-clock skew budget | 5.0 ps | 11.3x | EXCEEDS |
| 1.5 mm FR4 (10 Gbps degradation point) | 10.7 ps | 24.3x | EXCEEDS |
| modeled optical fan-out (V2, for contrast) | 50 fs | 0.11x | below |

Every one of the three electrical/PCB-based figures exceeds V4's
442 fs threshold, by a factor of 2 to over 24. The project's own
modeled optical-fan-out value is the only one that stays below it.

**Conclusion.** H8 is CONFIRMED: a real, physically ordinary
splitter-network design -- specifically electrical trace/PCB-based
distribution, using nothing more exotic than standard SerDes/DDR
layout practice -- plausibly exceeds V4's crossover-threshold base
skew, often by more than an order of magnitude. V4's "no crossover
even to N=2**40" result is therefore contingent on the specific
fan-out technology assumed (an equal-length-by-design optical/
photonic splitter), not a generic property of any possible
shared-trigger implementation. Combined with V5's finding that the
skew-scaling LAW itself (not just its base-skew magnitude) is also
topology-dependent, this sharpens this project's central open
engineering question from "does a crossover exist" to "which
fan-out technology is actually used" -- an electrical implementation
would need either a crossover-size budget analysis of its own (see
backlog item 9) or genuinely exotic length-matching effort (sub-mil,
sub-picosecond) to behave like the optical case this project's
headline numbers assumed.

**Caveats.** (1) This is a desk-check literature comparison against
cited reference figures, not a measurement or a new physical
simulation -- it establishes plausibility, not a specific real
splitter's actual skew. (2) Only PCB/electrical-trace and (via V2/V5)
optical/photonic fan-out were considered; other technologies named in
the backlog item's own phrasing (e.g. coaxial or waveguide RF power
dividers, cryogenic clock distribution) were not estimated. (3) The
conversion uses a single, conservative (slower, stripline) FR4
propagation velocity for all three electrical estimates; a faster
microstrip layer would shift the converted skews down by roughly 20%,
not enough to change any of the three verdicts. (4) Achievable PCB
skew depends heavily on design effort -- the cited figures are
ordinary-practice rules of thumb, not a hard floor; sufficiently
exotic serpentine length-tuning could in principle push an electrical
design's skew down toward or below threshold, just not under the
standard rules cited here.

## V9: each of H5's alternative skew-scaling laws has its own
closed-form crossover condition, qualitatively different in kind from
V4's sqrt(log2(N))-law threshold

**Setup.** V4's crossover-threshold derivation (a base-skew value
separating "crossover exists" from "no crossover") was specific to
V2's own sqrt(log2(N)) skew-scaling law. H5 introduced two
alternatives (`skew_scaling_sensitivity.py`): `skew_linear_n`
(pessimistic, non-tree fan-out) and `skew_constant` (optimistic,
equal-length-by-design optical splitter), and found qualitatively
that linear_n collapses fast and constant never degrades, at one
tested base skew (50 fs). Backlog item 9 asked for each law's own
closed-form condition, not just that qualitative confirmation.

Writing net gain as gain(N) = 1 + (N-1)*exp(-sigma_phi(N)**2) with
sigma_phi(N) = 2*pi*f0*sigma_time(N) (the same Ruze-type formula V4
used), and substituting each law's sigma_time(N)
(`src/thzswo/skew_law_crossover_conditions.py`,
`tests/test_skew_law_crossover_conditions.py`, 9 tests):

- Under `skew_constant`, sigma_phi(N) = K is CONSTANT (independent of
  N), so gain(N) = 1 + (N-1)*exp(-K**2) is linear in N with slope
  exp(-K**2) > 0 for any finite K -- monotonically increasing for
  every N, for every base skew. No interior maximum can exist.
- Under `skew_linear_n`, sigma_phi(N) = K*(N-1) grows with N. Writing
  x = N-1, gain = 1 + x*exp(-K**2*x**2); setting d(gain)/dx = 0 gives
  a genuine interior maximum at x* = 1/(K*sqrt(2)), i.e.
  N*_crossover = 1 + 1/(2*sqrt(2)*pi*f0*base_skew), for ANY nonzero
  base skew.

Both closed forms were cross-checked against an independent direct
numeric sweep (gain evaluated at every integer N from 1 to 128, same
route V4 and H4 used): for `constant`, across base skews from 1 fs to
10 ps, the sweep never finds a decreasing step, matching the
closed-form "never." For `linear_n`, across base skews from 1 fs to
1 ps, the sweep's discrete argmax (the integer N one step before the
first detected decrease) sits within 1.5 of the continuous analytic
N*_crossover at every tested value.

**Result.**

| law | closed-form condition | V2's own 50 fs base skew |
|---|---|---|
| sqrt(log2 N) (V4) | crossover iff base_skew > 442 fs | no crossover (50 fs is 8.8x below) |
| linear_n | crossover ALWAYS, at N* = 1 + 1/(2*sqrt2*pi*f0*base_skew) | N* = 8.5 |
| constant | crossover NEVER, for any base_skew | no crossover |

**Conclusion.** H9 is CONFIRMED, and the result is qualitatively
different in kind from V4's: V4's sqrt(log2(N)) law has a genuine
THRESHOLD -- a base skew value separating two regimes. Neither
alternative law has a threshold at all. `skew_constant` never has a
crossover, for any base skew whatsoever (the question "does a
crossover exist" has a fixed, base-skew-independent answer: no).
`skew_linear_n` always has one, for any nonzero base skew (the
question has a fixed answer: yes) -- the only free parameter is
WHERE it falls, given in closed form as N*_crossover. At V2's own
modeled 50 fs base skew, that closed form places the crossover at
N* = 8.5, which is consistent with, and sharper than, V5's
qualitative observation that linear_n had "already collapsed" well
before N=32. Combined with V4 and V8, this project's shared-trigger
architecture's large-N behavior is now characterized by a closed
form under all three skew-scaling laws H2/H4/H5 considered: whether
and where a crossover exists is read off directly from the fan-out
topology's assumed scaling law and the single-stage base skew, with
no numeric sweep required to answer either question for a new
operating point.

**Caveats.** (1) `linear_n_crossover_n_star`'s cross-check could not
be run at the extremes of the base-skew range tested in the
experiment script: at base_skew=1 fs the continuous N* (376) falls
outside the swept range (N up to 128, a computational convenience,
not a limitation of the closed form itself), and at base_skew=10 ps
the predicted decoherence is so severe (K**2 of order 300) that
double-precision floating point cannot resolve the resulting
sub-ulp differences in gain, so the numeric sweep reports no
decrease even though one exists in exact arithmetic -- both are
numerical range limitations of the cross-check, not disagreements
between the two routes, and are excluded from the test suite's
exact-match assertions accordingly. (2) Inherits V4's caveat that
these are closed-form properties of the assumed skew-scaling laws
themselves, not predictions about which law (or base skew) any real
fan-out network actually follows -- see V8 for that question.
