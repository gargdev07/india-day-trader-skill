# Leaderboard

Built from research/experiments.jsonl (every run, hash-chained) and research/strategy_status.json. Development-period figures, net of modelled costs, universe liquid200 for cash stocks; the latest data revision where one exists. Not a forecast of profit.

| strategy | status | stage reached | trades | avg net R | profit factor | max DD (R) | validation | holdout | runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gap_and_go@1 | RESEARCH | not testable | - | - | - | - | - | - | 2 |
| intraday_mean_reversion@1 | RESEARCH | not testable | - | - | - | - | - | - | 2 |
| vwap_reclaim@1 | RESEARCH | not testable | - | - | - | - | - | - | 2 |
| lowvol_momentum@1 | REJECTED | validation | 503 | 0.1906 | 1.576 | 18.03 | FAIL | - | 2 |
| fut_turn_of_month@1 | REJECTED | validation | 114 | 0.1565 | 1.539 | 8.46 | FAIL | - | 11 |
| momentum_12_1@1 | REJECTED | development | 513 | 0.1542 | 1.413 | 22.34 | - | - | 8 |
| rs_momentum@1 | REJECTED | validation | 510 | 0.1478 | 1.414 | 16.45 | FAIL | - | 12 |
| trend_pullback@1 | REJECTED | validation | 313 | 0.1309 | 1.414 | 17.29 | FAIL | - | 12 |
| frog_in_pan@1 | REJECTED | validation | 506 | 0.1232 | 1.325 | 32.39 | FAIL | - | 2 |
| high52_trend@1 | REJECTED | development | 2885 | 0.1122 | 1.304 | 127.55 | - | - | 8 |
| sector_momentum@1 | REJECTED | validation | 269 | 0.0911 | 1.236 | 18.22 | FAIL | - | 12 |
| residual_momentum@1 | REJECTED | validation | 506 | 0.0903 | 1.277 | 23.39 | FAIL | - | 2 |
| fut_vol_breakout@1 | REJECTED | validation | 259 | 0.0815 | 1.207 | 19.32 | FAIL | - | 9 |
| fut_basis_reversion@1 | REJECTED | validation | 177 | 0.0808 | 1.363 | 6.57 | FAIL | - | 9 |
| oversold@1 | REJECTED | development | 2633 | 0.0627 | 1.173 | 76.57 | - | - | 8 |
| opt_bull_put_spread@1 | REJECTED | validation | 103 | 0.0505 | 2.463 | 1.06 | FAIL | - | 8 |
| oversold_bounce@1 | REJECTED | development | 2359 | 0.0394 | 1.12 | 77.45 | - | - | 8 |
| fut_weekly_momentum@1 | REJECTED | development | 554 | 0.007 | 1.033 | 19.49 | - | - | 6 |
| rsi2_trend@1 | REJECTED | development | 7727 | 0.0069 | 1.037 | 158.23 | - | - | 8 |
| rvol_breakout@1 | REJECTED | development | 3446 | -0.0241 | 0.958 | 211.25 | - | - | 8 |
| reclaim_ma20@1 | REJECTED | development | 11997 | -0.0329 | 0.92 | 595.95 | - | - | 8 |
| fut_rsi2@1 | REJECTED | development | 137 | -0.0355 | 0.869 | 13.24 | - | - | 7 |
| opt_straddle_low_iv@1 | REJECTED | development | 55 | -0.0358 | 0.815 | 4.2 | - | - | 5 |
| opt_expiry_day_condor@1 | REJECTED | development | 476 | -0.0364 | 0.84 | 29.77 | - | - | 4 |
| volatility_expansion@1 | REJECTED | development | 10540 | -0.0408 | 0.923 | 620.04 | - | - | 8 |
| opt_monthly_condor@1 | REJECTED | development | 128 | -0.0419 | 0.778 | 8.22 | - | - | 5 |
| bull_flag@1 | REJECTED | development | 5045 | -0.055 | 0.863 | 413.98 | - | - | 8 |
| breakout_20d@1 | REJECTED | development | 13813 | -0.0577 | 0.869 | 973.08 | - | - | 8 |
| low_volatility@1 | REJECTED | development | 518 | -0.0597 | 0.864 | 58.28 | - | - | 1 |
| opt_weekly_condor@1 | REJECTED | development | 518 | -0.0805 | 0.619 | 42.71 | - | - | 5 |
| opt_expiry_straddle@1 | REJECTED | development | 492 | -0.1384 | 0.61 | 70.4 | - | - | 4 |
| fut_basis_carry@1 | REJECTED | development | 128 | -0.1782 | 0.651 | 23.21 | - | - | 6 |
| opt_breakout_long_weekly@1 | REJECTED | development | 263 | -0.1882 | 0.617 | 58.16 | - | - | 4 |
| fut_donchian@1 | REJECTED | development | 67 | -0.2258 | 0.649 | 24.16 | - | - | 7 |
| opt_tsmom_long_option@1 | REJECTED | development | 128 | -0.2612 | 0.547 | 33.43 | - | - | 4 |
| opt_tsmom_debit_spread@1 | REJECTED | development | 128 | -0.2649 | 0.515 | 33.91 | - | - | 4 |
| fut_tsmom@1 | REJECTED | development | 126 | -0.3391 | 0.437 | 42.81 | - | - | 7 |
| orb_15m@1 | REJECTED | not testable | - | - | - | - | - | - | 2 |
