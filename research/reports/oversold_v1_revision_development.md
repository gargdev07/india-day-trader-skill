# oversold@1: revision_development stage

Experiment E00126, 2026-11-06. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 2633 | yes |
| average net R | > 0.0 | 0.0627 | yes |
| profit factor (net) | >= 1.1 | 1.173 | yes |
| no look-ahead | 0 differences on data cut at the decision | {'price scale': 64} | **no** |

```json
{
 "trades": 2633,
 "win_rate": 0.5211,
 "avg_r": 0.1234,
 "avg_r_net": 0.0627,
 "sum_r_net": 164.97,
 "profit_factor": 1.173,
 "max_drawdown_r": 76.57,
 "net_inr": 165496.17,
 "costs_inr": 154901.95,
 "avg_hold_days": 4.8,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 86,
   "avg_r_net": 0.3776
  },
  "2021": {
   "trades": 316,
   "avg_r_net": 0.0602
  },
  "2022": {
   "trades": 752,
   "avg_r_net": -0.0258
  },
  "2023": {
   "trades": 434,
   "avg_r_net": 0.0021
  },
  "2024": {
   "trades": 486,
   "avg_r_net": 0.0083
  },
  "2025": {
   "trades": 559,
   "avg_r_net": 0.2288
  }
 },
 "performance": {
  "trades": 2633,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.619,
  "sortino": 1.087,
  "recovery_factor": 2.155,
  "worst_trade_r": -3.271,
  "tail_loss_5pct_r": -1.2203,
  "worst_month_r": -38.002,
  "round_trips_per_year": 493.4,
  "turnover_inr_per_year": 20161780.0,
  "cost_to_gross_profit": 0.1319,
  "cost_to_total_gross": 0.4835,
  "exposure": 0.7948,
  "avg_open_positions": 7.88,
  "max_consecutive_losses": 67,
  "positive_months": 0.625,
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
    "trades": 32,
    "sum_r_net": 17.345,
    "net_inr": 16869.55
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
    "trades": 21,
    "sum_r_net": -4.344,
    "net_inr": -4303.69
   },
   "2021-11": {
    "trades": 47,
    "sum_r_net": -14.332,
    "net_inr": -14150.75
   },
   "2021-12": {
    "trades": 89,
    "sum_r_net": 16.865,
    "net_inr": 16132.03
   },
   "2022-01": {
    "trades": 29,
    "sum_r_net": -20.186,
    "net_inr": -19549.95
   },
   "2022-02": {
    "trades": 95,
    "sum_r_net": -6.971,
    "net_inr": -7735.87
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
    "sum_r_net": -36.65,
    "net_inr": -33829.55
   },
   "2022-06": {
    "trades": 119,
    "sum_r_net": -3.739,
    "net_inr": -4240.16
   },
   "2022-07": {
    "trades": 10,
    "sum_r_net": 1.738,
    "net_inr": 954.86
   },
   "2022-08": {
    "trades": 2,
    "sum_r_net": 2.241,
    "net_inr": 2229.38
   },
   "2022-09": {
    "trades": 17,
    "sum_r_net": -9.127,
    "net_inr": -8722.16
   },
   "2022-10": {
    "trades": 54,
    "sum_r_net": 12.266,
    "net_inr": 12368.16
   },
   "2022-11": {
    "trades": 38,
    "sum_r_net": 2.755,
    "net_inr": 2926.46
   },
   "2022-12": {
    "trades": 76,
    "sum_r_net": 14.748,
    "net_inr": 14545.97
   },
   "2023-01": {
    "trades": 60,
    "sum_r_net": -38.002,
    "net_inr": -36634.97
   },
   "2023-02": {
    "trades": 107,
    "sum_r_net": -10.683,
    "net_inr": -9897.89
   },
   "2023-03": {
    "trades": 97,
    "sum_r_net": 6.974,
    "net_inr": 6539.52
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
    "trades": 33,
    "sum_r_net": -4.958,
    "net_inr": -4786.86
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
    "trades": 18,
    "sum_r_net": 0.839,
    "net_inr": 1528.75
   },
   "2024-02": {
    "trades": 27,
    "sum_r_net": -0.321,
    "net_inr": -290.97
   },
   "2024-03": {
    "trades": 42,
    "sum_r_net": 5.701,
    "net_inr": 5471.62
   },
   "2024-04": {
    "trades": 17,
    "sum_r_net": 0.71,
    "net_inr": 718.83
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
    "trades": 24,
    "sum_r_net": 7.202,
    "net_inr": 7085.67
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
    "trades": 175,
    "sum_r_net": 24.977,
    "net_inr": 25539.71
   },
   "2025-02": {
    "trades": 91,
    "sum_r_net": 7.572,
    "net_inr": 8969.52
   },
   "2025-03": {
    "trades": 108,
    "sum_r_net": 61.423,
    "net_inr": 59819.49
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
    "trades": 3,
    "sum_r_net": -0.129,
    "net_inr": -119.35
   },
   "2025-07": {
    "trades": 23,
    "sum_r_net": -13.502,
    "net_inr": -12912.79
   },
   "2025-08": {
    "trades": 81,
    "sum_r_net": 1.495,
    "net_inr": 1584.58
   },
   "2025-09": {
    "trades": 34,
    "sum_r_net": 16.318,
    "net_inr": 15911.12
   },
   "2025-10": {
    "trades": 33,
    "sum_r_net": 17.299,
    "net_inr": 16222.46
   }
  }
 },
 "look_ahead_audit": {
  "strategy": "oversold@1",
  "clean": false,
  "violations_total": 64,
  "by_test": {
   "price scale": 64
  },
  "shown": [
   {
    "test": "price scale",
    "where": "DBREALTY 2023-02-08",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-02-09",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-02-10",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-02-21",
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
    "where": "DCBBANK 2021-08-17",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-08-18",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-08-20",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-11-30",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2023-03-16",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2021-10-25",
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
    "where": "GAIL 2020-09-22",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-07-27",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-07-29",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-11-26",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-11-29",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-11-30",
    "detail": "signal True on prices as given, False after the change"
   }
  ],
  "cuts": 755,
  "values_compared": 2583391,
  "engine_trades_compared": 25092
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
