# Leaderboard

Built from research/experiments.jsonl (every run, hash-chained) and research/strategy_status.json. Development-period figures, net of modelled costs, universe liquid200 for cash stocks; the latest data revision where one exists. Not a forecast of profit.

| strategy | status | stage reached | trades | avg net R | profit factor | max DD (R) | validation | holdout | runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gap_and_go@1 | RESEARCH | not testable | - | - | - | - | - | - | 2 |
| intraday_mean_reversion@1 | RESEARCH | not testable | - | - | - | - | - | - | 2 |
| vwap_reclaim@1 | RESEARCH | not testable | - | - | - | - | - | - | 2 |
| momentum_12_1@1 | REJECTED | development | 508 | 0.1759 | 1.482 | 20.99 | - | - | 9 |
| lowvol_momentum@1 | REJECTED | validation | 502 | 0.1733 | 1.522 | 23.81 | FAIL | - | 4 |
| fut_turn_of_month@1 | REJECTED | validation | 114 | 0.1565 | 1.539 | 8.46 | FAIL | - | 11 |
| trend_pullback@1 | REJECTED | validation | 311 | 0.1395 | 1.449 | 17.29 | FAIL | - | 14 |
| frog_in_pan@1 | REJECTED | validation | 504 | 0.1322 | 1.355 | 29.66 | FAIL | - | 4 |
| residual_momentum@1 | REJECTED | validation | 506 | 0.1162 | 1.373 | 20.03 | FAIL | - | 4 |
| high52_trend@1 | REJECTED | development | 2891 | 0.1094 | 1.299 | 133.42 | - | - | 9 |
| sector_momentum@1 | REJECTED | validation | 269 | 0.1025 | 1.261 | 15.98 | FAIL | - | 14 |
| rs_momentum@1 | REJECTED | validation | 511 | 0.0858 | 1.235 | 22.75 | FAIL | - | 14 |
| fut_vol_breakout@1 | REJECTED | validation | 259 | 0.0815 | 1.207 | 19.32 | FAIL | - | 9 |
| fut_basis_reversion@1 | REJECTED | validation | 177 | 0.0808 | 1.363 | 6.57 | FAIL | - | 9 |
| oversold@1 | REJECTED | development | 2633 | 0.0622 | 1.171 | 80.07 | - | - | 9 |
| opt_bull_put_spread@1 | REJECTED | validation | 103 | 0.0504 | 2.463 | 1.06 | PASS | - | 10 |
| oversold_bounce@1 | REJECTED | development | 2359 | 0.04 | 1.122 | 77.41 | - | - | 9 |
| fut_weekly_momentum@1 | REJECTED | development | 554 | 0.007 | 1.033 | 19.49 | - | - | 6 |
| rsi2_trend@1 | REJECTED | development | 7709 | 0.0065 | 1.035 | 153.71 | - | - | 9 |
| rvol_breakout@1 | REJECTED | development | 3453 | -0.0275 | 0.952 | 221.61 | - | - | 9 |
| reclaim_ma20@1 | REJECTED | development | 12001 | -0.0351 | 0.915 | 621.85 | - | - | 9 |
| fut_rsi2@1 | REJECTED | development | 137 | -0.0355 | 0.869 | 13.24 | - | - | 7 |
| opt_expiry_day_condor@1 | REJECTED | development | 476 | -0.0364 | 0.84 | 29.77 | - | - | 4 |
| volatility_expansion@1 | REJECTED | development | 10540 | -0.041 | 0.923 | 623.73 | - | - | 10 |
| opt_monthly_condor@1 | REJECTED | development | 128 | -0.0529 | 0.733 | 9.65 | - | - | 6 |
| bull_flag@1 | REJECTED | development | 5042 | -0.0563 | 0.859 | 420.55 | - | - | 9 |
| breakout_20d@1 | REJECTED | development | 13821 | -0.0577 | 0.869 | 971.92 | - | - | 9 |
| low_volatility@1 | REJECTED | development | 518 | -0.0594 | 0.865 | 58.28 | - | - | 2 |
| opt_straddle_low_iv@1 | REJECTED | development | 55 | -0.0685 | 0.653 | 5.22 | - | - | 6 |
| opt_weekly_condor@1 | REJECTED | development | 518 | -0.0805 | 0.619 | 42.71 | - | - | 5 |
| opt_expiry_straddle@1 | REJECTED | development | 492 | -0.1384 | 0.61 | 70.4 | - | - | 4 |
| fut_basis_carry@1 | REJECTED | development | 128 | -0.1782 | 0.651 | 23.21 | - | - | 6 |
| opt_breakout_long_weekly@1 | REJECTED | development | 263 | -0.1882 | 0.617 | 58.16 | - | - | 4 |
| fut_donchian@1 | REJECTED | development | 67 | -0.2258 | 0.649 | 24.16 | - | - | 7 |
| opt_tsmom_long_option@1 | REJECTED | development | 128 | -0.28 | 0.514 | 35.85 | - | - | 5 |
| opt_tsmom_debit_spread@1 | REJECTED | development | 128 | -0.2852 | 0.478 | 36.51 | - | - | 5 |
| fut_tsmom@1 | REJECTED | development | 126 | -0.3391 | 0.437 | 42.81 | - | - | 7 |
| orb_15m@1 | REJECTED | not testable | - | - | - | - | - | - | 2 |
