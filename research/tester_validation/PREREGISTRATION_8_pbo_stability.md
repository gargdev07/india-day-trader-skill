# Pre-registration 8: how stable is opt_bull_put_spread's PBO?

Written 2026-11-11 **before any of the measurements below was run**. Development data only; the holdout is not read. This is a
measurement for the owner's decision: **it moves no status, opens no holdout and changes no gate.**

## Why

Under the execution-liquidity revision (protocol v17), opt_bull_put_spread's validation moved from FAIL to PASS. PBO fell from 0.405
to 0.238, while its base rules moved by 0.0001 R and some grid variants by up to 0.004 R. A check that flips on that little needs
measuring before anyone relies on it.

## What is measured

The strategy's 9 grid variants (protocol grid: short_mult 0.75 / 1.0 / 1.25 against wing_mult 1.5 / 1.75 / 2.0) are run once per
**execution setting**:
- **E4:** the previous model, without the liquidity policy;
- **base, adverse and severe:** engine 5 with the policy's ESTIMATED cost scenarios.

PBO (the engine's own `pbo_cscv`, unchanged) is then recomputed under four kinds of perturbation of the evaluation, never of the
strategy:

| family | perturbations |
| --- | --- |
| block count | 6, 8, 10 (the protocol's), 12, 14 |
| block boundaries | period start moved by 0 to 5 months (10 blocks) |
| leave one year out | each of the 6 development years dropped in turn (10 blocks) |
| date subsampling | 100 seeded draws (seeds 0 to 99), each dropping 10 % of signal dates from every variant alike (10 blocks) |

There are 117 PBO values per execution setting.

## Controls

The same procedure is run on two synthetic markets from tester validation 1 (`syn_event`, its own grid), with a known truth:
- **strong** (seed 1000): a planted edge, which passed PBO;
- **zero** (seed 1001): no edge.

They show what a stable pass and a stable fail look like under these perturbations.

## Reading, fixed now

For each execution setting, the share of the 117 values at or under 0.30 is reported, with the minimum, median and maximum:
- **stable pass:** at least 90 % at or under 0.30, under base **and** adverse;
- **stable fail:** at most 10 % at or under 0.30 under base;
- **unstable:** anything else. PBO then cannot be relied on for this strategy either way, and that is reported as the finding.

Whatever the reading, opt_bull_put_spread stays REJECTED. A future version would need its own pre-registration and its single holdout
look. This measurement is evidence for the owner's decision about whether to write one.
