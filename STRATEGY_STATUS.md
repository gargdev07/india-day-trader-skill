# Strategy status

Generated 2026-11-10 from `research/strategy_status.json` and `research/experiments.jsonl`; the live view is the dashboard and
`research/LEADERBOARD.md`. Figures are from each strategy's original development run: development period, net of modelled costs,
in R. **No strategy has passed every gate, so none is approved for paper trading.** Corrected figures after the EQ-series fix (protocol v15) are in `research/tester_validation/eq_series_revision.json` and `research/LEADERBOARD.md`; no verdict changed.

| strategy | kind | status | trades | avg net R | first failed checks (validation if it got there, else development) |
| --- | --- | --- | --- | --- | --- |
| breakout_20d@1 | per_stock | REJECTED | 13734 | -0.0572 | average net R, profit factor (net) |
| bull_flag@1 | per_stock | REJECTED | 5031 | -0.0576 | average net R, profit factor (net) |
| frog_in_pan@1 | cross_sectional | REJECTED | 506 | 0.1232 | PBO (CSCV) |
| fut_basis_carry@1 | futures | REJECTED | 128 | -0.1782 | average net R, profit factor (net) |
| fut_basis_reversion@1 | futures | REJECTED | 177 | 0.0808 | bootstrap lower 5 %, PBO (CSCV) |
| fut_donchian@1 | futures | REJECTED | 67 | -0.2243 | trades, average net R, profit factor (net) |
| fut_rsi2@1 | futures | REJECTED | 135 | -0.0487 | average net R, profit factor (net) |
| fut_tsmom@1 | futures | REJECTED | 126 | -0.3504 | average net R, profit factor (net) |
| fut_turn_of_month@1 | futures | REJECTED | 114 | 0.1565 | bootstrap lower 5 %, PBO (CSCV) |
| fut_vol_breakout@1 | futures | REJECTED | 259 | 0.0815 | bootstrap lower 5 %, parameter neighbours positive |
| fut_weekly_momentum@1 | futures | REJECTED | 554 | 0.007 | profit factor (net) |
| gap_and_go@1 | intraday | RESEARCH | - | - | not testable |
| high52_trend@1 | per_stock | REJECTED | 2873 | 0.1128 | - |
| intraday_mean_reversion@1 | intraday | RESEARCH | - | - | not testable |
| low_volatility@1 | cross_sectional | REJECTED | 518 | -0.0597 | average net R, profit factor (net) |
| lowvol_momentum@1 | cross_sectional | REJECTED | 503 | 0.1906 | PBO (CSCV) |
| momentum_12_1@1 | cross_sectional | REJECTED | 499 | 0.1572 | - |
| opt_breakout_long_weekly@1 | options | REJECTED | 263 | -0.1882 | average net R, profit factor (net) |
| opt_bull_put_spread@1 | options | REJECTED | 103 | 0.0509 | PBO (CSCV) |
| opt_expiry_day_condor@1 | options | REJECTED | 476 | -0.0364 | average net R, profit factor (net) |
| opt_expiry_straddle@1 | options | REJECTED | 492 | -0.1384 | average net R, profit factor (net) |
| opt_monthly_condor@1 | options | REJECTED | 128 | -0.0506 | average net R, profit factor (net) |
| opt_straddle_low_iv@1 | options | REJECTED | 55 | -0.0324 | trades, average net R, profit factor (net) |
| opt_tsmom_debit_spread@1 | options | REJECTED | 128 | -0.2649 | average net R, profit factor (net) |
| opt_tsmom_long_option@1 | options | REJECTED | 128 | -0.2612 | average net R, profit factor (net) |
| opt_weekly_condor@1 | options | REJECTED | 518 | -0.0805 | average net R, profit factor (net) |
| orb_15m@1 | intraday | REJECTED | - | - | not testable |
| oversold@1 | per_stock | REJECTED | 2635 | 0.0643 | - |
| oversold_bounce@1 | per_stock | REJECTED | 2353 | 0.0415 | - |
| reclaim_ma20@1 | per_stock | REJECTED | 11941 | -0.0333 | average net R, profit factor (net) |
| residual_momentum@1 | cross_sectional | REJECTED | 506 | 0.0903 | bootstrap lower 5 %, PBO (CSCV) |
| rs_momentum@1 | cross_sectional | REJECTED | 491 | 0.1084 | positive years (base rules) |
| rsi2_trend@1 | per_stock | REJECTED | 7684 | 0.0073 | profit factor (net) |
| rvol_breakout@1 | per_stock | REJECTED | 3416 | -0.0248 | average net R, profit factor (net) |
| sector_momentum@1 | cross_sectional | REJECTED | 266 | 0.0867 | bootstrap lower 5 %, PBO (CSCV), both universe halves, without the 5 best stocks |
| trend_pullback@1 | per_stock | REJECTED | 314 | 0.1408 | PBO (CSCV) |
| volatility_expansion@1 | per_stock | REJECTED | 10460 | -0.042 | average net R, profit factor (net) |
| vwap_reclaim@1 | intraday | RESEARCH | - | - | not testable |

## Closest candidates

- **lowvol_momentum** (batch 2): +0.19 R over 503 trades, profit factor 1.58. It passes every validation check except PBO (0.47 against 0.30): bootstrap lower bound +0.087 R, +0.147 R with costs doubled, walk-forward out-of-sample +0.094 R, all parameter neighbours positive, both universe halves positive, positive without its 5 best stocks.
- **frog_in_pan** (+0.12 R) and **rs_momentum** (+0.15 R): fail PBO only.
- They are rejected and stay rejected. Each is forward-tracked from 2026-11-02 (`config/live/forward.json`), as evidence for a
  future decision that would itself have to be pre-registered.
