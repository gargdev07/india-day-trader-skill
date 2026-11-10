# Pre-registration 9: PBO judged as a distribution, tested on the synthetic suite

Written 2026-11-11 **before the test below was run**. Synthetic markets only; no real strategy is judged, no gate changes by this
test, and nothing applies retroactively.

## The candidate rule

- **S (current):** PBO at 10 blocks, at most 0.30.
- **D (candidate):** the **median** PBO over the fixed evaluation set of pre-registration 8, at most 0.30. That set is 117 values:
  - block counts 6, 8, 10, 12 and 14;
  - period start moved 0 to 5 months;
  - each development year left out;
  - 100 seeded subsamples (seeds 0 to 99), each dropping 10 % of signal dates.

The threshold is unchanged; only what it is applied to changes.

## The test

Tester validation 1's 300 runs (10 scenarios × 30 seeds, `syn_event` and `syn_random` with their own grids) are rebuilt. Engine 5
reproduces the recorded runs (5 of 5 checked). For each run, every variant is re-run and both S and D are computed. **S must equal the
recorded PBO on every run**, as a consistency check. The full validation outcome under D is the recorded outcome with the PBO check's
result replaced by D's.

**Truth labels** (from the recorded results, fixed now):
- **cost-surviving edge:** strong, strong_thin, medium, medium_thin (average net R above zero on the recorded runs);
- **no tradable edge:** weak, zero, zero_thin, random_on_zero, random_on_edge, loser.

## Adoption criteria (all must hold; otherwise S stays)

| id | criterion |
| --- | --- |
| A1 | Under D, the full gate still meets tester validation 1: strong passes at least 24 of 30; zero, zero_thin, random_on_zero and random_on_edge pass at most 3 of 30 each; loser passes 0 |
| A2 | On the no-tradable-edge scenarios pooled (180 runs), D's PBO check passes no more often than S's |
| A3 | On the cost-surviving-edge scenarios pooled (120 runs), D's PBO check passes at least as often as S's minus 5 percentage points |
| A4 | S equals the recorded PBO on all 300 runs (otherwise the test is void) |

**If adopted,** D applies only to strategy versions registered after its own protocol change. Every recorded verdict stands, and no rejected
strategy is re-judged by it.
