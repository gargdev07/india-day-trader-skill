# oversold@1: revision_development stage

Experiment E00307, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 2655 | yes |
| average net R | > 0.0 | 0.0626 | yes |
| profit factor (net) | >= 1.1 | 1.172 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {'price scale': 56} | **no** |

```json
{
 "trades": 2655,
 "win_rate": 0.5209,
 "avg_r": 0.1233,
 "avg_r_net": 0.0626,
 "sum_r_net": 166.16,
 "profit_factor": 1.172,
 "max_drawdown_r": 78.8,
 "net_inr": 166165.24,
 "costs_inr": 156156.61,
 "avg_hold_days": 4.8,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 85,
   "avg_r_net": 0.3787
  },
  "2021": {
   "trades": 319,
   "avg_r_net": 0.0587
  },
  "2022": {
   "trades": 760,
   "avg_r_net": -0.0266
  },
  "2023": {
   "trades": 437,
   "avg_r_net": -0.001
  },
  "2024": {
   "trades": 492,
   "avg_r_net": 0.0114
  },
  "2025": {
   "trades": 562,
   "avg_r_net": 0.2319
  }
 },
 "performance": {
  "trades": 2655,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.622,
  "sortino": 1.092,
  "recovery_factor": 2.109,
  "worst_trade_r": -3.271,
  "tail_loss_5pct_r": -1.2223,
  "worst_month_r": -38.122,
  "round_trips_per_year": 497.6,
  "turnover_inr_per_year": 20326629.0,
  "cost_to_gross_profit": 0.1318,
  "cost_to_total_gross": 0.4845,
  "exposure": 0.7973,
  "avg_open_positions": 7.935,
  "max_consecutive_losses": 68,
  "positive_months": 0.6406,
  "monthly": {
   "2020-07": {
    "trades": 4,
    "sum_r_net": 2.436,
    "net_inr": 2388.48
   },
   "2020-08": {
    "trades": 3,
    "sum_r_net": 0.947,
    "net_inr": 932.72
   },
   "2020-09": {
    "trades": 30,
    "sum_r_net": 0.311,
    "net_inr": 191.55
   },
   "2020-10": {
    "trades": 31,
    "sum_r_net": 17.061,
    "net_inr": 16587.35
   },
   "2020-11": {
    "trades": 14,
    "sum_r_net": 9.89,
    "net_inr": 9718.82
   },
   "2020-12": {
    "trades": 3,
    "sum_r_net": 1.547,
    "net_inr": 1522.0
   },
   "2021-01": {
    "trades": 5,
    "sum_r_net": -4.345,
    "net_inr": -4216.83
   },
   "2021-02": {
    "trades": 12,
    "sum_r_net": 5.439,
    "net_inr": 5376.05
   },
   "2021-03": {
    "trades": 13,
    "sum_r_net": 6.033,
    "net_inr": 5744.99
   },
   "2021-04": {
    "trades": 24,
    "sum_r_net": 3.037,
    "net_inr": 3114.71
   },
   "2021-05": {
    "trades": 5,
    "sum_r_net": 4.449,
    "net_inr": 4205.28
   },
   "2021-06": {
    "trades": 3,
    "sum_r_net": 1.994,
    "net_inr": 1940.49
   },
   "2021-07": {
    "trades": 11,
    "sum_r_net": -3.711,
    "net_inr": -3627.89
   },
   "2021-08": {
    "trades": 70,
    "sum_r_net": -1.073,
    "net_inr": -1008.06
   },
   "2021-09": {
    "trades": 13,
    "sum_r_net": 6.661,
    "net_inr": 6419.84
   },
   "2021-10": {
    "trades": 22,
    "sum_r_net": -5.417,
    "net_inr": -5344.48
   },
   "2021-11": {
    "trades": 48,
    "sum_r_net": -14.168,
    "net_inr": -13989.99
   },
   "2021-12": {
    "trades": 90,
    "sum_r_net": 17.488,
    "net_inr": 16752.2
   },
   "2022-01": {
    "trades": 29,
    "sum_r_net": -20.186,
    "net_inr": -19549.95
   },
   "2022-02": {
    "trades": 95,
    "sum_r_net": -5.188,
    "net_inr": -5966.18
   },
   "2022-03": {
    "trades": 114,
    "sum_r_net": 34.219,
    "net_inr": 33442.31
   },
   "2022-04": {
    "trades": 12,
    "sum_r_net": -8.148,
    "net_inr": -7692.71
   },
   "2022-05": {
    "trades": 185,
    "sum_r_net": -38.122,
    "net_inr": -35291.27
   },
   "2022-06": {
    "trades": 120,
    "sum_r_net": -3.526,
    "net_inr": -4040.15
   },
   "2022-07": {
    "trades": 12,
    "sum_r_net": 0.239,
    "net_inr": -517.0
   },
   "2022-08": {
    "trades": 3,
    "sum_r_net": 4.17,
    "net_inr": 4151.24
   },
   "2022-09": {
    "trades": 17,
    "sum_r_net": -9.127,
    "net_inr": -8722.16
   },
   "2022-10": {
    "trades": 54,
    "sum_r_net": 11.984,
    "net_inr": 12086.7
   },
   "2022-11": {
    "trades": 38,
    "sum_r_net": 2.755,
    "net_inr": 2926.46
   },
   "2022-12": {
    "trades": 80,
    "sum_r_net": 12.326,
    "net_inr": 12122.61
   },
   "2023-01": {
    "trades": 60,
    "sum_r_net": -37.12,
    "net_inr": -35750.93
   },
   "2023-02": {
    "trades": 107,
    "sum_r_net": -10.683,
    "net_inr": -9897.89
   },
   "2023-03": {
    "trades": 99,
    "sum_r_net": 5.645,
    "net_inr": 5219.26
   },
   "2023-04": {
    "trades": 39,
    "sum_r_net": 33.643,
    "net_inr": 33317.97
   },
   "2023-05": {
    "trades": 15,
    "sum_r_net": -2.156,
    "net_inr": -2041.87
   },
   "2023-06": {
    "trades": 4,
    "sum_r_net": -0.721,
    "net_inr": -722.8
   },
   "2023-07": {
    "trades": 11,
    "sum_r_net": 2.729,
    "net_inr": 2676.77
   },
   "2023-08": {
    "trades": 18,
    "sum_r_net": -3.61,
    "net_inr": -3409.56
   },
   "2023-09": {
    "trades": 6,
    "sum_r_net": -0.881,
    "net_inr": -857.98
   },
   "2023-10": {
    "trades": 34,
    "sum_r_net": -4.972,
    "net_inr": -4800.83
   },
   "2023-11": {
    "trades": 42,
    "sum_r_net": 18.164,
    "net_inr": 17602.31
   },
   "2023-12": {
    "trades": 6,
    "sum_r_net": 0.239,
    "net_inr": 125.97
   },
   "2024-01": {
    "trades": 19,
    "sum_r_net": 1.815,
    "net_inr": 2468.49
   },
   "2024-02": {
    "trades": 27,
    "sum_r_net": -0.321,
    "net_inr": -290.97
   },
   "2024-03": {
    "trades": 44,
    "sum_r_net": 4.271,
    "net_inr": 4048.19
   },
   "2024-04": {
    "trades": 18,
    "sum_r_net": 0.803,
    "net_inr": 810.71
   },
   "2024-05": {
    "trades": 24,
    "sum_r_net": 0.664,
    "net_inr": 485.46
   },
   "2024-06": {
    "trades": 5,
    "sum_r_net": 8.128,
    "net_inr": 7990.24
   },
   "2024-07": {
    "trades": 6,
    "sum_r_net": 2.409,
    "net_inr": 2385.04
   },
   "2024-08": {
    "trades": 26,
    "sum_r_net": 9.122,
    "net_inr": 8995.01
   },
   "2024-09": {
    "trades": 27,
    "sum_r_net": -0.98,
    "net_inr": -939.41
   },
   "2024-10": {
    "trades": 108,
    "sum_r_net": -14.405,
    "net_inr": -13880.79
   },
   "2024-11": {
    "trades": 132,
    "sum_r_net": 6.077,
    "net_inr": 5709.11
   },
   "2024-12": {
    "trades": 37,
    "sum_r_net": -10.219,
    "net_inr": -9783.93
   },
   "2025-01": {
    "trades": 173,
    "sum_r_net": 25.686,
    "net_inr": 26236.11
   },
   "2025-02": {
    "trades": 93,
    "sum_r_net": 7.424,
    "net_inr": 8833.51
   },
   "2025-03": {
    "trades": 108,
    "sum_r_net": 61.718,
    "net_inr": 60129.52
   },
   "2025-04": {
    "trades": 25,
    "sum_r_net": 9.825,
    "net_inr": 9179.9
   },
   "2025-05": {
    "trades": 5,
    "sum_r_net": 0.861,
    "net_inr": 965.27
   },
   "2025-06": {
    "trades": 4,
    "sum_r_net": 1.713,
    "net_inr": 1232.19
   },
   "2025-07": {
    "trades": 23,
    "sum_r_net": -13.502,
    "net_inr": -12912.79
   },
   "2025-08": {
    "trades": 82,
    "sum_r_net": 0.417,
    "net_inr": 507.03
   },
   "2025-09": {
    "trades": 34,
    "sum_r_net": 16.318,
    "net_inr": 15911.12
   },
   "2025-10": {
    "trades": 34,
    "sum_r_net": 18.085,
    "net_inr": 16968.68
   }
  }
 },
 "skipped_entries": {
  "total": 85,
  "by_reason": {
   "below 1 share by risk or capital": 85
  }
 },
 "survivorship_check": {
  "clean": true,
  "reason": "",
  "missing_total": 0,
  "missing_shown": [],
  "master_symbols": 2662,
  "candidates": 2891,
  "ended_symbols": 215
 },
 "fill_audit": {
  "clean": true,
  "checked": 2655,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 2655,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "oversold@1",
  "clean": false,
  "violations_total": 56,
  "by_test": {
   "price scale": 56
  },
  "shown": [
   {
    "test": "price scale",
    "where": "DBREALTY 2022-05-12",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2022-05-17",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-02-02",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-02-06",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-02-07",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-02-22",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-02-23",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-08-12",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-08-13",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-08-24",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-12-30",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-02-24",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-03-07",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-03-08",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2022-02-14",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2022-02-22",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2022-02-24",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-07-28",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-07-29",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-11-22",
    "detail": "signal True on prices as given, False after the change"
   }
  ],
  "cuts": 773,
  "values_compared": 2627288,
  "engine_trades_compared": 25286
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
