# Experiment Backlog

Ordered list of what to try next. Items move here when proposed, and
out (to `VALIDATED_KNOWLEDGE.md` or `FAILED_EXPERIMENTS.md`) once run.

1. **H1: decoherence law vs. jitter magnitude at THz carrier
   frequencies.** DONE -- see `VALIDATED_KNOWLEDGE.md` V1.
2. **H2: single-shared-trigger vs. independently-triggered
   architecture comparison.** DONE -- see `VALIDATED_KNOWLEDGE.md` V2.
3. **H3: beam steering via per-row programmable trigger delay.** DONE
   -- see `VALIDATED_KNOWLEDGE.md` V3.
4. **H4: crossover array size under the shared-trigger skew-scaling
   model.** DONE -- see `VALIDATED_KNOWLEDGE.md` V4.
5. **H5: Sensitivity to the shared-trigger skew-scaling assumption.**
   DONE -- see `VALIDATED_KNOWLEDGE.md` V5.
6. **Finite-switch-speed / realistic trigger-edge model.** V1/V2 use
   an idealized instantaneous gate edge for the main results, though
   `element_waveform`'s `edge_s` parameter already supports a
   raised-cosine taper (as in tva-antenna's own finite-switch-speed
   check, V4 there). Rerun V1/V2 with a nonzero, representative edge
   time to see whether the jitter/coherence conclusions are sensitive
   to switch rise time, independent of trigger jitter.
7. **Delay-line bit-depth threshold as a function of array size and
   max steering angle.** V3 found 8 bits already negligible relative
   to H2's shared-trigger jitter floor at N=16, up to 60 deg, and 4-6
   bits clearly insufficient. Map the actual bit-depth threshold
   (where quantization sigma crosses the shared-jitter sigma) as a
   function of N and max steering angle, rather than the single (N=16,
   60 deg) operating point checked here.
8. **Whether a real splitter-network design ever exceeds V4's
   crossover-threshold base skew.** V4 found the modeled 50 fs base
   skew is ~8.8x below the threshold (442 fs at 0.3 THz) at which a
   crossover array size would appear. Backlog item 5 (alternative
   skew-scaling assumptions) already questions the sqrt(log2 N) growth
   law itself; this item specifically asks whether any physically
   plausible splitter/fan-out design (e.g. lossy electrical traces at
   very high stage counts, not the equal-length-by-design optical case
   already flagged) could push the realized base skew above 442 fs.
9. **Re-run V4's crossover analysis under the linear_n and constant
   skew-scaling laws from V5.** V4's crossover-threshold derivation
   assumed V2's sqrt(log2 N) law specifically. V5 found linear_n
   collapses to zero recovery by N=32 (clearly already "crossed over"
   well inside V4's checked range) and constant never degrades at all
   (clearly never crosses over) -- work out each law's own closed-form
   crossover condition, not just confirm the qualitative direction.
