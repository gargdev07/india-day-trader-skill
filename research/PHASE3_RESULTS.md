# Phase 3 results (2026-11-03)

> These figures are from before 10 missing weekend sessions were added. Re-running changed no
> verdict: see `DATA_REVISION_RESULTS.md`.

These results come from protocol v2 (`docs/VALIDATION_PROTOCOL.md`). The
protocol was committed before any run (commits `fa521b2` and `6e19dfd`).

- **Data:** NSE EQ bhavcopies 2016–2026, split- and bonus-adjusted.
- **Universe:** point-in-time liquid200.
- **Development period:** 2020-07-01 to 2025-10-31.
- **Records:** every run is in `research/experiments.jsonl` (20 records,
  hash chain intact). Each stage has its own report in `research/reports/`,
  and the standings are in `research/LEADERBOARD.md`.

## Outcome

**No strategy passed validation, so no holdout was used.** The five new daily
strategies are REJECTED, each by a check written down before it ran.

| strategy | development | validation | the check(s) that failed |
| --- | --- | --- | --- |
| trend_pullback | PASS: 314 trades, +0.141 R | FAIL | PBO 0.69. Picking the best of its 9 variants in sample does not carry out of sample: the variants' differences are noise |
| rs_momentum | PASS: 491 trades, +0.108 R | FAIL | Positive in only 2 of 5 years (2021 +0.18, 2022 −0.02, 2023 +0.27, 2024 −0.00, 2025 −0.17). Every other check passed |
| sector_momentum | PASS: 266 trades, +0.087 R | FAIL | Bootstrap lower bound −0.057; PBO 0.40; negative in the less liquid half; negative without its 5 best stocks |
| rvol_breakout | FAIL: 3,416 trades, −0.025 R | not run | Average net R negative |
| volatility_expansion | FAIL: 10,460 trades, −0.042 R | not run | Average net R negative |

R is the loss at the stop. "+0.14 R" means the average trade made 14 % of
what it risked, after costs.

### What the failures say

- **rs_momentum came closest.** It held up under doubled costs, 10 and 20 bps
  slippage, all 9 parameter neighbours, PBO 0.22, both universe halves and
  removing its best stocks. It failed on stability: its whole edge comes from
  2021 and 2023, and 2025 lost money. It may be a regime-dependent effect,
  but under the rules that is not enough.
- **trend_pullback** has a positive base result in 4 of 5 years. However, its
  grid neighbours range from −0.005 to +0.14 R, and the CSCV test shows that
  the in-sample ranking of variants does not hold out of sample. The base
  result is therefore not distinguishable from luck among similar rules.
- **No trade was dropped** over an unconfirmed price jump in any validated
  strategy, so that rule did not flatter these results.

## Reference runs: the eight daily strategies rejected earlier

These were re-run once on the new data and universe for the leaderboard.
Their status does not change, and their holdout was spent in earlier phases.

| strategy | trades | avg net R | development gate |
| --- | --- | --- | --- |
| momentum_12_1 | 499 | +0.157 | would pass |
| high52_trend | 2,873 | +0.113 | would pass |
| oversold | 2,635 | +0.064 | would pass |
| oversold_bounce | 2,353 | +0.042 | would pass |
| rsi2_trend | 7,684 | +0.007 | fails (profit factor 1.04) |
| reclaim_ma20, breakout_20d, bull_flag | 5,031 to 13,734 | −0.03 to −0.06 | fail |

**Four earlier rejects look positive here.** They do on a different universe
(point-in-time liquid200 rather than today's Nifty 100), a different period
(2020-07 to 2025-10) and different costs. That is a reason for interest, not a
result:

- passing development is the weakest of the three gates;
- these strategies have been looked at repeatedly, so their multiple-testing
  burden is high;
- their 2025–26 holdout has already been seen.

Any of them can return only as a new version whose rules are written before
it is run. Even then, only forward paper data would be unseen for it.

## Not testable

vwap_reclaim, intraday_mean_reversion, gap_and_go and orb_15m are not
testable. The only free 5-minute history lies inside the holdout. They stay
RESEARCH until an intraday history exists, either collected forward or from a
vendor.

## Data work done for this phase

- **More history.** NSE cash bhavcopies 2016-01 to 2021-10 were added (1,519
  days, none failed), so the adjusted series now covers 2016–2026: 4.62
  million rows and 3,402 stocks.
- **Parser fix.** Some 2020 legacy files write `13-Jul-20`; the parser now
  reads that.
- **Bonus detection.** The band missed 1:2 and 1:3 bonuses (OIL showed a false
  −37 % on 2018-03-27). After widening it, 731 events are confirmed.
- **Universe fix.** A delisted stock could keep its universe place on stale
  volume. Found by a test before any run, and fixed as protocol v2.

## What this means

On free end-of-day data, after realistic costs, with a protocol that cannot
be tuned after the fact, **none of the 13 testable daily strategies in this
repository qualifies for paper trading**. That is the system working as
intended: a backtest that cannot reject would be worthless.
