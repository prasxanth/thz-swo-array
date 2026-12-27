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
   model.** Extend V2's N sweep well beyond 64 (e.g. to 256, 1024)
   under the stated sqrt(log2 N) shared-skew growth assumption, to
   see whether net coherent gain (not just recovery fraction) ever
   turns over and starts falling with N.
5. **Sensitivity to the shared-trigger skew-scaling assumption.**
   V2's sqrt(log2 N) growth law for splitter-network skew is a
   modeling choice, not derived from a specific physical fan-out
   design. Test alternative scalings (linear in N, no growth at all
   for an optical/photonic splitter with equal-length-by-design
   paths) to see how sensitive the headline recovery-fraction numbers
   are to this assumption.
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
