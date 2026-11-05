# Leaderboard

Built from research/experiments.jsonl (every run, hash-chained) and research/strategy_status.json. Development-period figures, net of modelled costs, universe liquid200 for cash stocks; the latest data revision where one exists. Not a forecast of profit.

| strategy | status | stage reached | trades | avg net R | profit factor | max DD (R) | validation | holdout | runs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gap_and_go@1 | RESEARCH | not testable | - | - | - | - | - | - | 1 |
| intraday_mean_reversion@1 | RESEARCH | not testable | - | - | - | - | - | - | 1 |
| vwap_reclaim@1 | RESEARCH | not testable | - | - | - | - | - | - | 1 |
| fut_turn_of_month@1 | REJECTED | validation | 114 | 0.1565 | 1.539 | 8.46 | FAIL | - | 4 |
| momentum_12_1@1 | REJECTED | development | 498 | 0.1525 | 1.415 | 21.76 | - | - | 2 |
| trend_pullback@1 | REJECTED | validation | 313 | 0.1309 | 1.414 | 17.29 | FAIL | - | 4 |
| rs_momentum@1 | REJECTED | validation | 490 | 0.1135 | 1.322 | 16.45 | FAIL | - | 4 |
| high52_trend@1 | REJECTED | development | 2886 | 0.1118 | 1.303 | 128.59 | - | - | 2 |
| sector_momentum@1 | REJECTED | validation | 265 | 0.085 | 1.217 | 18.22 | FAIL | - | 4 |
| oversold@1 | REJECTED | development | 2633 | 0.0627 | 1.173 | 76.57 | - | - | 2 |
| opt_bull_put_spread@1 | REJECTED | validation | 103 | 0.051 | 2.48 | 1.06 | FAIL | - | 4 |
| oversold_bounce@1 | REJECTED | development | 2359 | 0.0394 | 1.12 | 77.45 | - | - | 2 |
| rsi2_trend@1 | REJECTED | development | 7727 | 0.0069 | 1.037 | 158.23 | - | - | 2 |
| rvol_breakout@1 | REJECTED | development | 3446 | -0.0241 | 0.958 | 211.25 | - | - | 2 |
| reclaim_ma20@1 | REJECTED | development | 11998 | -0.033 | 0.92 | 595.95 | - | - | 2 |
| fut_rsi2@1 | REJECTED | development | 137 | -0.0355 | 0.869 | 13.24 | - | - | 2 |
| opt_straddle_low_iv@1 | REJECTED | development | 55 | -0.0358 | 0.815 | 4.2 | - | - | 2 |
| volatility_expansion@1 | REJECTED | development | 10540 | -0.0408 | 0.923 | 620.04 | - | - | 2 |
| opt_monthly_condor@1 | REJECTED | development | 128 | -0.0478 | 0.753 | 8.97 | - | - | 2 |
| bull_flag@1 | REJECTED | development | 5045 | -0.055 | 0.863 | 413.98 | - | - | 2 |
| breakout_20d@1 | REJECTED | development | 13813 | -0.0577 | 0.869 | 973.08 | - | - | 2 |
| opt_weekly_condor@1 | REJECTED | development | 518 | -0.0805 | 0.619 | 42.71 | - | - | 2 |
| fut_donchian@1 | REJECTED | development | 67 | -0.2258 | 0.649 | 24.16 | - | - | 2 |
| fut_tsmom@1 | REJECTED | development | 126 | -0.3391 | 0.437 | 42.81 | - | - | 2 |
| orb_15m@1 | REJECTED | not testable | - | - | - | - | - | - | 1 |
