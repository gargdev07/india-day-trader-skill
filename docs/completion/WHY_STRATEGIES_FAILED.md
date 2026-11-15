# Why 35 of 38 strategies are rejected

Every number is from the research registry (`research/experiments.jsonl`), on the development period 2020-07 to 2025-10, net of costs, on the corrected data (protocol v21). "R" is profit or loss per trade measured in units of the initial risk.

**A rejection is a finding, not a defect.** Making these strategies pass would mean one of two things:

* lowering the gates, or
* changing rules until the 2020 to 2025 backtest looks good.

Either one produces a strategy that fits the past and loses money in the future. Neither was done, and every gate is as it was written before any result was seen.

## What was legitimately fixed this session

| fix | effect on verdicts |
| --- | --- |
| look-ahead in five setups (minimum price on split-adjusted prices) corrected in v2 | none: still unprofitable after costs, or fail validation |
| ETFs removed from the stock universe (protocol v20) | low_volatility turns positive in development, then fails validation |
| tester bugs behind the "engine prefix" flags (engines v2 and v3, earlier) confirmed fixed | none |
| opt_bull_put_spread v2 taken through the sealed holdout (needed the git commit you authorised) | profitable on unseen data (+0.052 R, 7 of 8 winners), but **8 trades** against the pre-registered minimum of 15 |
| momentum_12_1 and high52_trend, never validated before, taken through validation (v2) | high52_trend: positive in only 2 of 5 years |
| momentum_12_1 v2 lacked a PBO grid, so PBO could not be computed; grid registered first (protocol v21), then v3 | **PBO 0.92**: its result depends on one lucky parameter choice |

## The failures, grouped by cause

### 1. They lose money after costs (19 strategies)

The average trade is negative after brokerage, STT, stamp duty and slippage. No gate can rescue a negative expectancy.

**Cash equities.**

| strategy | trades | average net R | profit factor |
| --- | --- | --- | --- |
| breakout_20d | 14,128 | -0.052 | 0.88 |
| bull_flag | 5,239 | -0.052 | 0.87 |
| reclaim_ma20 | 12,160 | -0.017 | 0.96 |
| rvol_breakout | 3,488 | -0.030 | 0.95 |
| volatility_expansion | 10,586 | -0.041 | 0.92 |

**Index futures.**

| strategy | average net R |
| --- | --- |
| fut_basis_carry | -0.178 |
| fut_donchian | -0.226 (67 trades) |
| fut_rsi2 | -0.036 |
| fut_tsmom | -0.339 |

**Index options.**

| strategy | average net R |
| --- | --- |
| opt_breakout_long_weekly | -0.188 |
| opt_expiry_day_condor | -0.036 |
| opt_expiry_straddle | -0.138 |
| opt_monthly_condor | -0.053 |
| opt_straddle_low_iv | -0.069 (55 trades) |
| opt_tsmom_debit_spread | -0.285 |
| opt_tsmom_long_option | -0.280 |
| opt_weekly_condor | -0.081 |

**Barely positive, below the profit-factor gate of 1.1.**

| strategy | average net R | profit factor |
| --- | --- | --- |
| rsi2_trend | +0.008 | 1.04 |
| fut_weekly_momentum | +0.007 | 1.03 |

These earn roughly their own costs.

**What this means.** Classic chart setups (breakouts, flags, moving-average reclaims) and simple trend rules on Indian large and mid caps do not survive realistic Indian costs. The short-term setups trade too often, and costs take any small edge.

### 2. Profitable in the backtest, but the profit is not robust (14 versions)

These pass development, so they are positive after costs, but fail validation, which asks whether the profit is real or luck.

| strategy | development | why validation failed |
| --- | --- | --- |
| momentum_12_1 v3 | +0.181 R, PF 1.50 | PBO 0.92: the chosen parameters are the lucky ones among their neighbours |
| high52_trend v2 | +0.127 R, PF 1.36 | positive in only 2 of 5 years: the profit is concentrated in a few years |
| trend_pullback | +0.144 R, PF 1.47 | PBO above 0.3 |
| frog_in_pan | +0.119 R, PF 1.32 | PBO above 0.3 |
| lowvol_momentum | +0.162 R, PF 1.48 | PBO above 0.3 |
| residual_momentum | +0.122 R, PF 1.40 | PBO above 0.3 |
| sector_momentum | +0.100 R | bootstrap lower bound below 0, PBO, and it depends on its 5 best stocks |
| rs_momentum | +0.084 R | bootstrap lower bound below 0, and too few positive years |
| low_volatility | +0.062 R (after the ETF fix) | bootstrap lower bound below 0 |
| oversold v2 | +0.065 R | bootstrap lower bound and PBO |
| oversold_bounce v2 | +0.045 R | bootstrap, double costs and PBO |
| fut_basis_reversion | +0.081 R | bootstrap and PBO |
| fut_turn_of_month | +0.157 R (114 trades) | bootstrap and PBO |
| fut_vol_breakout | +0.082 R | bootstrap and parameter neighbours |

**What this means.** Cross-sectional momentum on NSE (momentum, low-volatility momentum, residual momentum, trend pullback) shows the strongest raw returns. But with only about 500 monthly-rebalance trades in five years, the tests cannot tell a real edge from a lucky parameter choice.

**What would settle it.** More independent data, not more tuning:

* forward paper trading;
* a longer history before 2020;
* a separate market.

### 3. Passed everything except the holdout's sample size (1)

* **opt_bull_put_spread v2:** profitable in development, validation and the unseen holdout year.
* Its holdout had **8 trades**. The rule set before any run requires 15. A monthly strategy with a trend filter produces about 8 to 10 trades a year, so one holdout year was always marginal.
* It is rejected by its own pre-registered gate. Its numbers are the most encouraging in the registry.

### 4. Not testable (3) and one already rejected without data

* gap_and_go, intraday_mean_reversion, vwap_reclaim: need 5-minute history for 2020 to 2025. The cheapest source is Zerodha Kite Connect, about Rs 500 for a month, and needs your approval (`INTRADAY_DATA_SOURCES.md`).
* orb_15m: rejected in an earlier phase, for the same data reason.

## What is worth doing next (all honest, none loosens a gate)

1. **5-minute data.** Approve the Kite Connect month to test the three intraday strategies properly.
2. **opt_bull_put_spread, a forward test.** Its holdout was too short, not wrong. A pre-registered **forward paper** test from 2026-11-02, with the gate unchanged at 15 trades (about 18 months), is the honest way to get the sample. It would need a protocol amendment that defines that stage before it starts.
3. **New hypotheses, written down before testing.** Each with a holdout it has never seen, rather than re-tuning the 35.
