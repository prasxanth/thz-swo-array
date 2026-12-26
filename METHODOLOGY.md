# Methodology

General-purpose lessons this project learned about catching its own
mistakes, independent of any one finding's physics. See the sibling
projects' own `METHODOLOGY.md` files for the lessons they recorded.

## M1: when comparing two normalizations of the "same" quantity, define both explicitly and check they agree at a known limit before trusting a sweep

The first version of `array_coherence.simulate_combined_power`
normalized the time-domain combined peak power only by the
single-element peak power, giving N^2 at zero jitter (the correct
value for "combined power relative to one element's power"). But
`closed_form_coherent_gain` was defined as combined power relative to
*incoherent summing of N elements* (N at zero jitter, falling toward
1 as jitter grows) -- a different, if related, normalization. The
mismatch was caught immediately by a regression test
(`test_zero_jitter_gives_ideal_coherent_gain_of_n` passed, but
`test_time_domain_simulation_converges_to_closed_form_narrowband_limit`
and `test_simulated_power_never_exceeds_ideal_coherent_bound` both
failed at the zero-jitter limit, where the two routes should agree
exactly) before either function was used in an experiment. Fixed by
dividing the time-domain route by an additional factor of N, matching
the closed-form convention. The general lesson: when two independent
computational routes are meant to validate each other, write the
test that checks their known-limit agreement *before* running any
experiment that depends on both, not after a surprising result
appears.
