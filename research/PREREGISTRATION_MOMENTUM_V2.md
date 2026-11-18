# Pre-registration: momentum v2, as a portfolio (fix plan B9)

**Status: FROZEN, 18 Nov 2026.** Both open points were decided by the user before anything ran:
- the cash holdout counts as **secondary** evidence (section "What has already been seen");
- it is scored under **protocol v22** (section "Gates").

This file's SHA-256 is recorded in `research/experiments.jsonl` as a `preregistration` record, **before** any code for
it is run on market data. Any later change is a new pre-registration, not an edit.

## Why

The audit's item 4: momentum is the one family with a consistent positive development result, but it was tested as
single-name trades with an ATR stop, not as what it is, a monthly portfolio. In B1's rescore on one Rs 1 lakh account
(`research/PORTFOLIO_RESCORE.md`, development period only), momentum_12_1@1 made 13.33 % CAGR in its Rs 70,000 sleeve
against 18.99 % for NIFTYBEES: positive, but behind the index, with 131 entries refused (exposure cap, whole shares,
the sleeve's drawdown pause).

## What has already been seen (stated before anything runs)

- **The holdout year has been seen for this family.** momentum_12_1@1's go-live test on 1 Nov 2026
  (`research/RESULTS.md`) reported its last 12 months, which is the protocol's holdout (1 Nov 2025 – 30 Oct 2026):
  -0.264 R on 57 trades. The variants below were written on 17 Nov 2026 by people who knew that. The holdout is
  therefore **not** a clean test for momentum v2. The user decided (18 Nov 2026):
  - the holdout is still run once and its result recorded;
  - it counts as **secondary**: a holdout FAIL is final, but a holdout PASS is not enough. Paper approval needs the
    forward paper test below as well.
- Development-period results exist for momentum_12_1@1-3, lowvol_momentum@1, residual_momentum@1 and frog_in_pan@1
  (single-name rules, ATR stop, top 10). They are on record and do not move. Every variant below is a new version.
- The trial count for the deflated Sharpe ratio includes every one of those trials plus the 48 variants here.

## The rules, frozen

**Universe.** liquid200, point in time, exactly protocol v21's rule (`india_quant.research.data.liquid_universe`):
on the first session of each month, the 200 EQ stocks with the highest median traded value over the previous 63
sessions, closing at Rs 50 or more and traded in the 5 sessions before; fund units (ISIN starting INF) excluded;
computed only from data before that session; membership for the calendar month.

**Rebalance.** The first NSE session of each month. Scores use closes up to the previous session only.

**Signals.** Four families, each scored on every liquid200 member with enough history (a stock without it is not
ranked; nothing is filled in):

| family | score (higher is better) | history needed |
| --- | --- | --- |
| `plain` | the return from 252 to 21 sessions before the rebalance (12-1) | 252 sessions |
| `high52` | the previous close divided by the highest high of the last 252 sessions (George and Hwang, 2004) | 252 sessions |
| `lowvol` | the 12-1 return divided by the standard deviation of daily returns over the last 252 sessions | 252 sessions |
| `residual` | the sum of the residuals from 252 to 21 sessions back, from a regression of the stock's daily returns on the Nifty 50's over the last 252 sessions, divided by the residuals' standard deviation (Blitz, Huij and Martens, 2011) | 202 of 252 sessions with both prices |

The Nifty 50 series is the research context's own (`india_quant.research.data`, the same series momentum_12_1@1 used).

**Portfolio.** Each family has the same 12 variants:
- top N: 10, 15 or 20 by score;
- weights: equal, or inverse volatility (1 / the 63-session standard deviation of daily returns, normalised);
- regime filter: off, or on. On means: when the Nifty 50 closes at or below its 200-day average on the session before
  the rebalance, no new names are bought that month and every held name is sold at the rebalance open.

**The base variant** of every family, the one its verdict is about: top 15, equal weight, regime filter off. The other
11 are for PBO and sensitivity only, never chosen afterwards.

**Holding.** At each rebalance, a name still in the top N is kept (no round trip); a name that left is sold at the
open; new names are bought at the open. Weights are reset only for names bought, so a kept name is not traded to
re-weight it.

**No per-name stop.** Nothing is sold between rebalances except by the account's own limits (below).

## Execution, costs and limits

- **Fills:** at the rebalance session's open, sent after the open (the user's decision of 18 Nov 2026), adverse by the
  cash half-spread for the stock's 20-session median traded value (fix plan B7). B6's protection band is then measured
  from the open, so no entry is missed.
- **Costs:** `zerodha_nse` (`costs.DEFAULT`, verified). `kotak_neo:api` is reported beside it as secondary, because
  Kotak's tariff has not been reconciled against a real contract note yet (fix plan B5).
- **Account:** one Rs 1 lakh account, the momentum sleeve's limits from `config/limits/portfolio.json` (the live profile
  of `india_quant.research.portfolio`, B2), whole shares only. Every refused entry is counted with its reason.

## Scoring (B1)

`india_quant.research.portfolio.evaluate`: CAGR, maximum drawdown, Sharpe, Sortino, Calmar, beta, turnover, costs, and
excess return against:
- **NIFTYBEES** (investable Nifty 50);
- **the Nifty 200 stand-in:** an equal-weight, monthly-rebalanced basket of the same liquid200 members, with the same
  costs and fills. qdata holds no Nifty 200 index history, and the first Nifty 200 ETF (GROWWN200) lists in Feb 2025;
- **Nifty200 Momentum 30:** the MOMOMENTUM ETF (Motilal Oswal Nifty 200 Momentum 30 ETF), from its first session on
  17 Feb 2022. Before that, the comparison is reported as not available.

The deflated Sharpe ratio (B8) is computed on each base variant's monthly return series, with N from section 0.3 of the
fix plan, reported three ways (trials, versions, families) as in `research/GATE_CALIBRATION.md`.

## Gates

**Protocol v22** (`config/research/protocol.json`, locked in `research/protocol_lock.json`), the cross-sectional
gates, unchanged:
- **development:** at least 100 trades; average net R > 0; net profit factor ≥ 1.10;
- **validation:** block-bootstrap lower 5 % > 0; average net R > 0 at costs × 2 and at 10 bps slippage; walk-forward
  out-of-sample average net R > 0 and the base variant positive in at least 3 of 5 years; at least 70 % of the
  family's 12 variants with average net R > 0; both universe halves positive; positive without the 5 best stocks.
  PBO over the 12 variants is computed and **reported, not a gate** (these are new versions, registered after
  2026-11-18);
- **holdout (secondary, read once):** at least 20 trades; average net R > 0, and > 0 at costs × 1.5.

**The unit of R.** These rules have no stop, so a trade's R is its net return divided by a fixed **10 % of its entry
value** (1 R = a 10 % move). Every gate above is a sign or a ratio test, so this scale changes no pass or fail; it only
makes the numbers comparable with the rest of the leaderboard. A **trade** is one name from its entry to its exit, so a
name kept across rebalances is one trade.

The deflated Sharpe ratio is reported beside the verdict, never as a gate (B8: at the measured spread of trial Sharpes
it rejects every planted edge).

## Procedure

1. Settle the two open points above. Commit this file. Record it in `research/experiments.jsonl`.
2. Implement the four families and the portfolio rules as new registry versions, with unit tests on synthetic data
   only. Commit.
3. Run development (signals 1 Jul 2020 – 31 Oct 2025), then validation, from a committed clean tree. Record every
   variant.
4. A family that passes validation gets its one holdout run (1 Nov 2025 – 30 Oct 2026), recorded, read once.
5. A family that passes then trades in the forward paper book only. Paper approval needs the forward test and the
   user's decision.
6. **FAIL is final** for a family: no v3 to rescue it.

**Done when:** one recorded verdict per family, whatever it is.
