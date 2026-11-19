# Leaderboard

Built from research/experiments.jsonl (every run, hash-chained) and research/strategy_status.json. Development-period figures, net of modelled costs, universe liquid200 for cash stocks; the latest data revision where one exists. Not a forecast of profit.

| strategy | status | stage reached | trades | avg net R | profit factor | max DD (R) | validation | holdout | runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| mom2_plain@1 | PAPER_APPROVED | holdout | 326 | 1.2894 | 3.332 | 39.52 | PASS | PASS | 4 |
| mom2_lowvol@1 | PAPER_APPROVED | holdout | 346 | 1.0013 | 3.162 | 38.31 | PASS | PASS | 4 |
| mom2_high52@1 | PAPER_APPROVED | holdout | 708 | 0.2325 | 1.723 | 38.69 | PASS | PASS | 4 |
| gap_and_go | RESEARCH | - | - | - | - | - | - | - | 3 |
| gap_and_go@1 | RESEARCH | not testable | - | - | - | - | - | - | 2 |
| intraday_mean_reversion@1 | RESEARCH | not testable | - | - | - | - | - | - | 2 |
| vwap_reclaim@1 | RESEARCH | not testable | - | - | - | - | - | - | 2 |
| momentum_12_1@1 | REJECTED | development | 508 | 0.1811 | 1.499 | 20.99 | - | - | 10 |
| momentum_12_1@2 | REJECTED | validation | 508 | 0.1811 | 1.499 | 20.99 | FAIL | - | 2 |
| momentum_12_1@3 | REJECTED | validation | 508 | 0.1811 | 1.499 | 20.99 | FAIL | - | 2 |
| lowvol_momentum@1 | REJECTED | validation | 503 | 0.1619 | 1.482 | 24.63 | FAIL | - | 6 |
| fut_turn_of_month@1 | REJECTED | validation | 114 | 0.1565 | 1.539 | 8.46 | FAIL | - | 13 |
| trend_pullback@1 | REJECTED | validation | 311 | 0.1439 | 1.472 | 15.39 | FAIL | - | 16 |
| mom2_residual@1 | REJECTED | holdout | 855 | 0.1288 | 1.451 | 37.95 | PASS | FAIL | 4 |
| high52_trend@1 | REJECTED | development | 2849 | 0.1265 | 1.361 | 88.89 | - | - | 10 |
| high52_trend@2 | REJECTED | validation | 2849 | 0.1265 | 1.361 | 88.89 | FAIL | - | 2 |
| residual_momentum@1 | REJECTED | validation | 507 | 0.1223 | 1.398 | 20.03 | FAIL | - | 6 |
| frog_in_pan@1 | REJECTED | validation | 504 | 0.1187 | 1.316 | 30.78 | FAIL | - | 6 |
| sector_momentum@1 | REJECTED | validation | 268 | 0.1002 | 1.257 | 16.72 | FAIL | - | 16 |
| rs_momentum@1 | REJECTED | validation | 511 | 0.0843 | 1.232 | 22.75 | FAIL | - | 16 |
| fut_vol_breakout@1 | REJECTED | validation | 259 | 0.0815 | 1.207 | 19.32 | FAIL | - | 11 |
| fut_basis_reversion@1 | REJECTED | validation | 177 | 0.0808 | 1.363 | 6.57 | FAIL | - | 11 |
| oversold@2 | REJECTED | development | 2714 | 0.0645 | 1.177 | 82.43 | FAIL | - | 3 |
| oversold@1 | REJECTED | development | 2655 | 0.0626 | 1.172 | 78.8 | - | - | 10 |
| low_volatility@1 | REJECTED | development | 512 | 0.0624 | 1.168 | 44.62 | FAIL | - | 4 |
| opt_bull_put_spread@1 | REJECTED | validation | 103 | 0.0504 | 2.463 | 1.06 | PASS | - | 12 |
| opt_bull_put_spread@2 | REJECTED | holdout | 103 | 0.0504 | 2.463 | 1.06 | PASS | FAIL | 4 |
| oversold_bounce@2 | REJECTED | development | 2422 | 0.0448 | 1.138 | 76.19 | FAIL | - | 3 |
| oversold_bounce@1 | REJECTED | development | 2375 | 0.0412 | 1.126 | 77.48 | - | - | 10 |
| rsi2_trend@1 | REJECTED | development | 7761 | 0.008 | 1.043 | 156.0 | - | - | 10 |
| fut_weekly_momentum@1 | REJECTED | development | 554 | 0.007 | 1.033 | 19.49 | - | - | 7 |
| reclaim_ma20@2 | REJECTED | development | 12160 | -0.0166 | 0.958 | 472.23 | - | - | 2 |
| reclaim_ma20@1 | REJECTED | development | 11900 | -0.0182 | 0.954 | 480.89 | - | - | 10 |
| rvol_breakout@1 | REJECTED | development | 3488 | -0.0297 | 0.948 | 228.84 | - | - | 10 |
| fut_rsi2@1 | REJECTED | development | 137 | -0.0355 | 0.869 | 13.24 | - | - | 8 |
| opt_expiry_day_condor@1 | REJECTED | development | 476 | -0.0364 | 0.84 | 29.77 | - | - | 5 |
| volatility_expansion@1 | REJECTED | development | 10586 | -0.0414 | 0.922 | 632.29 | - | - | 11 |
| breakout_20d@2 | REJECTED | development | 14128 | -0.0515 | 0.883 | 928.78 | - | - | 2 |
| bull_flag@2 | REJECTED | development | 5239 | -0.0518 | 0.87 | 425.4 | - | - | 2 |
| opt_monthly_condor@1 | REJECTED | development | 128 | -0.0529 | 0.733 | 9.65 | - | - | 7 |
| bull_flag@1 | REJECTED | development | 5085 | -0.0562 | 0.86 | 430.65 | - | - | 10 |
| breakout_20d@1 | REJECTED | development | 13853 | -0.0569 | 0.871 | 970.83 | - | - | 10 |
| opt_straddle_low_iv@1 | REJECTED | development | 55 | -0.0685 | 0.653 | 5.22 | - | - | 7 |
| opt_weekly_condor@1 | REJECTED | development | 518 | -0.0805 | 0.619 | 42.71 | - | - | 6 |
| opt_expiry_straddle@1 | REJECTED | development | 492 | -0.1384 | 0.61 | 70.4 | - | - | 5 |
| fut_basis_carry@1 | REJECTED | development | 128 | -0.1782 | 0.651 | 23.21 | - | - | 7 |
| opt_breakout_long_weekly@1 | REJECTED | development | 263 | -0.1882 | 0.617 | 58.16 | - | - | 5 |
| fut_donchian@1 | REJECTED | development | 67 | -0.2258 | 0.649 | 24.16 | - | - | 8 |
| opt_tsmom_long_option@1 | REJECTED | development | 128 | -0.28 | 0.514 | 35.85 | - | - | 6 |
| opt_tsmom_debit_spread@1 | REJECTED | development | 128 | -0.2852 | 0.478 | 36.51 | - | - | 6 |
| fut_tsmom@1 | REJECTED | development | 126 | -0.3391 | 0.437 | 42.81 | - | - | 8 |
| orb_15m@1 | REJECTED | not testable | - | - | - | - | - | - | 2 |
| momentum_v2 | None | - | - | - | - | - | - | - | 1 |
