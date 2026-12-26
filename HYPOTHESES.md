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

**Status: BACKLOG (not yet investigated).** Requires adding element
geometry (positions) and a far-field array-factor model with
direction-dependent path-length phase, on top of V1/V2's timing-only
model -- see `EXPERIMENT_BACKLOG.md`.

## H4: there is a crossover array size beyond which adding more elements, at a fixed per-architecture jitter budget, stops improving (or starts hurting) total coherent output

**Status: BACKLOG (not yet investigated).** V2's shared-trigger
recovery fraction declines slowly with N (99.1% at N=2 to 94.8% at
N=64); whether this decline eventually reverses net coherent gain
growth at very large N, under the stated splitter-stage-skew scaling,
is not yet checked -- see `EXPERIMENT_BACKLOG.md`.
