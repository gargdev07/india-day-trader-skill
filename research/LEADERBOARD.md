# Leaderboard

Built from research/experiments.jsonl (every run, hash-chained) and research/strategy_status.json. Development-period figures, net of modelled costs, universe liquid200. Not a forecast of profit.

| strategy | status | stage reached | trades | avg net R | profit factor | max DD (R) | validation | holdout | runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gap_and_go@1 | RESEARCH | not testable | - | - | - | - | - | - | 1 |
| intraday_mean_reversion@1 | RESEARCH | not testable | - | - | - | - | - | - | 1 |
| vwap_reclaim@1 | RESEARCH | not testable | - | - | - | - | - | - | 1 |
| momentum_12_1@1 | REJECTED | development | 499 | 0.1572 | 1.433 | 23.45 | - | - | 1 |
| fut_turn_of_month@1 | REJECTED | validation | 114 | 0.1565 | 1.539 | 8.36 | FAIL | - | 2 |
| trend_pullback@1 | REJECTED | validation | 314 | 0.1408 | 1.457 | 17.29 | FAIL | - | 2 |
| high52_trend@1 | REJECTED | development | 2873 | 0.1128 | 1.305 | 121.3 | - | - | 1 |
| rs_momentum@1 | REJECTED | validation | 491 | 0.1084 | 1.308 | 16.02 | FAIL | - | 2 |
| sector_momentum@1 | REJECTED | validation | 266 | 0.0867 | 1.222 | 19.84 | FAIL | - | 2 |
| oversold@1 | REJECTED | development | 2635 | 0.0643 | 1.178 | 76.57 | - | - | 1 |
| opt_bull_put_spread@1 | REJECTED | validation | 103 | 0.0509 | 2.477 | 1.06 | FAIL | - | 2 |
| oversold_bounce@1 | REJECTED | development | 2353 | 0.0415 | 1.127 | 72.28 | - | - | 1 |
| rsi2_trend@1 | REJECTED | development | 7684 | 0.0073 | 1.039 | 158.47 | - | - | 1 |
| rvol_breakout@1 | REJECTED | development | 3416 | -0.0248 | 0.957 | 215.91 | - | - | 1 |
| opt_straddle_low_iv@1 | REJECTED | development | 55 | -0.0324 | 0.83 | 4.2 | - | - | 1 |
| reclaim_ma20@1 | REJECTED | development | 11941 | -0.0333 | 0.919 | 590.01 | - | - | 1 |
| volatility_expansion@1 | REJECTED | development | 10460 | -0.042 | 0.921 | 638.88 | - | - | 1 |
| fut_rsi2@1 | REJECTED | development | 135 | -0.0487 | 0.825 | 14.95 | - | - | 1 |
| opt_monthly_condor@1 | REJECTED | development | 128 | -0.0506 | 0.742 | 9.34 | - | - | 1 |
| breakout_20d@1 | REJECTED | development | 13734 | -0.0572 | 0.871 | 978.04 | - | - | 1 |
| bull_flag@1 | REJECTED | development | 5031 | -0.0576 | 0.857 | 434.32 | - | - | 1 |
| opt_weekly_condor@1 | REJECTED | development | 518 | -0.0805 | 0.619 | 42.71 | - | - | 1 |
| fut_donchian@1 | REJECTED | development | 67 | -0.2243 | 0.651 | 24.07 | - | - | 1 |
| fut_tsmom@1 | REJECTED | development | 126 | -0.3504 | 0.425 | 44.21 | - | - | 1 |
| orb_15m@1 | REJECTED | not testable | - | - | - | - | - | - | 1 |
