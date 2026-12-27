# Hypotheses

Numbered H1, H2, ... in the order investigated, never renumbered.
Each entry records the question, its status, and a pointer to the
`VALIDATED_KNOWLEDGE.md` or `FAILED_EXPERIMENTS.md` entry that
resolved it.

## H1: per-element switch timing jitter degrades an SWO array's coherent combined power according to the standard random-phase-error array decoherence law, and at THz carrier frequencies even picosecond-scale jitter is already a large phase error

**Status: RESOLVED (confirmed).** See `VALIDATED_KNOWLEDGE.md` V1.

## H2: a single-shared-trigger architecture (one trigger pulse, small geometry-driven path-length skew between elements) recovers most of the ideal coherent gain that independently-triggered elements (each with its own switch/laser timing jitter) lose to decoherence

**Status: RESOLVED (confirmed).** See `VALIDATED_KNOWLEDGE.md` V2.

## H3: phase-programmable per-row trigger delay lets the array steer its beam, and steering angle interacts with the jitter/coherence budget established in H1/H2

**Status: RESOLVED (confirmed).** See `VALIDATED_KNOWLEDGE.md` V3.

## H4: there is a crossover array size beyond which adding more elements, at a fixed per-architecture jitter budget, stops improving (or starts hurting) total coherent output

**Status: RESOLVED (refuted as literally stated; general law
confirmed).** At V2's actual modeled shared-trigger base skew (50 fs),
no crossover exists even out to N = 2**40 -- net coherent gain keeps
growing (sublinearly) without limit. But a general, derived condition
for exactly when a crossover WOULD exist under this skew-scaling law
is confirmed by both an analytic derivation and an independent direct
numeric sweep. See `VALIDATED_KNOWLEDGE.md` V4.

## H5: V2's headline shared-trigger recovery-fraction numbers (94.8-99.1% across N=2-64) are sensitive to the assumed sqrt(log2 N) skew-scaling law, and alternative physically plausible fan-out topologies give materially different large-N behavior

**Status: RESOLVED (confirmed).** See `VALIDATED_KNOWLEDGE.md` V5.

## H6: V1's decoherence-law and V2's architecture-comparison conclusions are not materially changed by a realistic, non-instantaneous switch edge, independent of trigger timing jitter

**Status: RESOLVED (confirmed).** See `VALIDATED_KNOWLEDGE.md` V6.

## H7: the delay-line bit-depth threshold V3 spot-checked at one (N, steering angle) operating point follows a closed form that generalizes across array size and max steering angle

**Status: RESOLVED (confirmed).** See `VALIDATED_KNOWLEDGE.md` V7.

## H8: a physically plausible splitter/fan-out design -- specifically an ordinary, lossy electrical trace/PCB-based distribution network -- can exceed V4's derived crossover-threshold base skew (442 fs at 0.3 THz)

**Status: RESOLVED (confirmed, via literature-grounded estimate, not a new simulation).** See `VALIDATED_KNOWLEDGE.md` V8.

## H9: each of H5's alternative shared-trigger skew-scaling laws (linear_n, constant) has its own closed-form crossover condition, distinct from V4's sqrt(log2(N))-law threshold

**Status: RESOLVED (confirmed).** See `VALIDATED_KNOWLEDGE.md` V9.
