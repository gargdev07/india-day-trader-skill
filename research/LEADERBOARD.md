# Leaderboard

Built from research/experiments.jsonl (every run, hash-chained) and research/strategy_status.json. Development-period figures, net of modelled costs, universe liquid200 for cash stocks; the latest data revision where one exists. Not a forecast of profit.

| strategy | status | stage reached | trades | avg net R | profit factor | max DD (R) | validation | holdout | runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mom2_plain@1 | PAPER_ACTIVE | holdout | 326 | 1.2769 | 3.325 | 42.95 | PASS | PASS | 10 |
| mom2_lowvol@1 | PAPER_ACTIVE | holdout | 347 | 1.0262 | 3.278 | 35.96 | PASS | PASS | 10 |
| mom2_high52@1 | PAPER_ACTIVE | holdout | 708 | 0.2405 | 1.737 | 39.32 | PASS | PASS | 10 |
| momentum_12_1@1 | REJECTED | development | 508 | 0.1811 | 1.499 | 20.99 | - | - | 13 |
| momentum_12_1@2 | REJECTED | validation | 508 | 0.1811 | 1.499 | 20.99 | FAIL | - | 8 |
| momentum_12_1@3 | REJECTED | validation | 508 | 0.1811 | 1.499 | 20.99 | FAIL | - | 8 |
| mom2_residual@1 | REJECTED | holdout | 855 | 0.1764 | 1.636 | 43.43 | PASS | FAIL | 10 |
| lowvol_momentum@1 | REJECTED | validation | 503 | 0.1619 | 1.482 | 24.63 | FAIL | - | 12 |
| fut_turn_of_month@1 | REJECTED | validation | 114 | 0.1565 | 1.539 | 8.46 | FAIL | - | 19 |
| trend_pullback@1 | REJECTED | validation | 311 | 0.1439 | 1.472 | 15.39 | FAIL | - | 20 |
| high52_trend@1 | REJECTED | development | 2849 | 0.1265 | 1.361 | 88.89 | - | - | 13 |
| high52_trend@2 | REJECTED | validation | 2849 | 0.1265 | 1.361 | 88.89 | FAIL | - | 8 |
| residual_momentum@1 | REJECTED | validation | 507 | 0.1223 | 1.398 | 20.03 | FAIL | - | 10 |
| frog_in_pan@1 | REJECTED | validation | 504 | 0.1187 | 1.316 | 30.78 | FAIL | - | 12 |
| sector_momentum@1 | REJECTED | validation | 268 | 0.1002 | 1.257 | 16.72 | FAIL | - | 20 |
| rs_momentum@1 | REJECTED | validation | 511 | 0.088 | 1.244 | 21.9 | FAIL | - | 20 |
| fut_vol_breakout@1 | REJECTED | validation | 259 | 0.0815 | 1.207 | 19.32 | FAIL | - | 17 |
| fut_basis_reversion@1 | REJECTED | validation | 177 | 0.0808 | 1.363 | 6.57 | FAIL | - | 17 |
| oversold@2 | REJECTED | development | 2713 | 0.0644 | 1.177 | 82.42 | FAIL | - | 7 |
| low_volatility@1 | REJECTED | development | 512 | 0.0624 | 1.168 | 44.62 | FAIL | - | 10 |
| oversold@1 | REJECTED | development | 2654 | 0.0624 | 1.172 | 78.8 | - | - | 12 |
| opt_bull_put_spread@1 | REJECTED | validation | 103 | 0.0504 | 2.463 | 1.06 | PASS | - | 18 |
| opt_bull_put_spread@2 | REJECTED | holdout | 103 | 0.0504 | 2.463 | 1.06 | PASS | FAIL | 10 |
| oversold_bounce@2 | REJECTED | development | 2419 | 0.0446 | 1.137 | 76.73 | FAIL | - | 7 |
| oversold_bounce@1 | REJECTED | development | 2372 | 0.041 | 1.125 | 78.02 | - | - | 12 |
| rsi2_trend@1 | REJECTED | development | 7762 | 0.0081 | 1.043 | 155.99 | - | - | 12 |
| fut_weekly_momentum@1 | REJECTED | development | 554 | 0.007 | 1.033 | 19.49 | - | - | 10 |
| reclaim_ma20@2 | REJECTED | development | 12163 | -0.0166 | 0.958 | 474.22 | - | - | 4 |
| reclaim_ma20@1 | REJECTED | development | 11903 | -0.0183 | 0.954 | 482.89 | - | - | 12 |
| rvol_breakout@1 | REJECTED | development | 3489 | -0.0303 | 0.947 | 231.04 | - | - | 12 |
| fut_rsi2@1 | REJECTED | development | 137 | -0.0355 | 0.869 | 13.24 | - | - | 11 |
| opt_expiry_day_condor@1 | REJECTED | development | 476 | -0.0364 | 0.84 | 29.77 | - | - | 8 |
| volatility_expansion@1 | REJECTED | development | 10587 | -0.0417 | 0.921 | 635.74 | - | - | 13 |
| breakout_20d@2 | REJECTED | development | 14130 | -0.0515 | 0.883 | 930.4 | - | - | 5 |
| bull_flag@2 | REJECTED | development | 5239 | -0.0516 | 0.871 | 424.06 | - | - | 5 |
| opt_monthly_condor@1 | REJECTED | development | 128 | -0.0529 | 0.733 | 9.65 | - | - | 10 |
| bull_flag@1 | REJECTED | development | 5085 | -0.0559 | 0.86 | 429.32 | - | - | 13 |
| breakout_20d@1 | REJECTED | development | 13855 | -0.057 | 0.871 | 972.45 | - | - | 14 |
| opt_straddle_low_iv@1 | REJECTED | development | 55 | -0.0685 | 0.653 | 5.22 | - | - | 10 |
| opt_weekly_condor@1 | REJECTED | development | 518 | -0.0805 | 0.619 | 42.71 | - | - | 9 |
| opt_expiry_straddle@1 | REJECTED | development | 492 | -0.1384 | 0.61 | 70.4 | - | - | 8 |
| fut_basis_carry@1 | REJECTED | development | 128 | -0.1782 | 0.651 | 23.21 | - | - | 10 |
| opt_breakout_long_weekly@1 | REJECTED | development | 263 | -0.1882 | 0.617 | 58.16 | - | - | 8 |
| fut_donchian@1 | REJECTED | development | 67 | -0.2258 | 0.649 | 24.16 | - | - | 11 |
| opt_tsmom_long_option@1 | REJECTED | development | 128 | -0.28 | 0.514 | 35.85 | - | - | 9 |
| opt_tsmom_debit_spread@1 | REJECTED | development | 128 | -0.2852 | 0.478 | 36.51 | - | - | 9 |
| fut_tsmom@1 | REJECTED | development | 126 | -0.3391 | 0.437 | 42.81 | - | - | 11 |
| gap_and_go | REJECTED | - | - | - | - | - | - | - | 4 |
| gap_and_go@1 | REJECTED | not testable | - | - | - | - | - | - | 2 |
| intraday_mean_reversion@1 | REJECTED | not testable | - | - | - | - | - | - | 2 |
| orb_15m@1 | REJECTED | not testable | - | - | - | - | - | - | 2 |
| vwap_reclaim@1 | REJECTED | not testable | - | - | - | - | - | - | 2 |
| momentum_v2 | None | - | - | - | - | - | - | - | 1 |

## Intraday research

A `not testable` stage in this daily leaderboard means the daily OHLC runner cannot test that definition. The seven intraday candidates were evaluated separately on Kotak 5-minute history; see [intraday_revision_B3.md](reports/intraday_revision_B3.md). The registered `vwap_reclaim`, `intraday_mean_reversion`, `gap_and_go`, and `orb_15m` versions are all REJECTED. The preregistered `gap_and_go` confirmatory result is in [gap_and_go_confirmatory.json](gap_and_go_confirmatory.json).
