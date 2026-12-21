# bull_flag@1: revision_development stage

Experiment E00475, 2026-12-13. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 5085 | yes |
| average net R | > 0.0 | -0.0559 | **no** |
| profit factor (net) | >= 1.1 | 0.86 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {'price scale': 73} | **no** |

```json
{
 "trades": 5085,
 "win_rate": 0.4439,
 "avg_r": 0.0017,
 "avg_r_net": -0.0559,
 "sum_r_net": -284.28,
 "profit_factor": 0.86,
 "max_drawdown_r": 429.32,
 "net_inr": -278252.74,
 "costs_inr": 283519.78,
 "avg_hold_days": 5.0,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 703,
   "avg_r_net": 0.1216
  },
  "2021": {
   "trades": 1050,
   "avg_r_net": -0.1054
  },
  "2022": {
   "trades": 874,
   "avg_r_net": -0.1313
  },
  "2023": {
   "trades": 829,
   "avg_r_net": 0.0551
  },
  "2024": {
   "trades": 1007,
   "avg_r_net": -0.1239
  },
  "2025": {
   "trades": 622,
   "avg_r_net": -0.1048
  }
 },
 "performance": {
  "trades": 5085,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.863,
  "sortino": -0.999,
  "recovery_factor": -0.662,
  "worst_trade_r": -3.9499,
  "tail_loss_5pct_r": -1.2599,
  "worst_month_r": -53.656,
  "round_trips_per_year": 952.9,
  "turnover_inr_per_year": 35566955.0,
  "cost_to_gross_profit": 0.1546,
  "cost_to_total_gross": 53.8291,
  "exposure": 0.9548,
  "avg_open_positions": 15.653,
  "max_consecutive_losses": 48,
  "positive_months": 0.4062,
  "monthly": {
   "2020-07": {
    "trades": 103,
    "sum_r_net": 32.312,
    "net_inr": 31392.52
   },
   "2020-08": {
    "trades": 142,
    "sum_r_net": 7.281,
    "net_inr": 7262.15
   },
   "2020-09": {
    "trades": 73,
    "sum_r_net": -10.088,
    "net_inr": -9910.59
   },
   "2020-10": {
    "trades": 84,
    "sum_r_net": 3.108,
    "net_inr": 3198.35
   },
   "2020-11": {
    "trades": 102,
    "sum_r_net": 36.397,
    "net_inr": 35916.7
   },
   "2020-12": {
    "trades": 188,
    "sum_r_net": 7.67,
    "net_inr": 7237.21
   },
   "2021-01": {
    "trades": 137,
    "sum_r_net": -53.656,
    "net_inr": -53058.16
   },
   "2021-02": {
    "trades": 100,
    "sum_r_net": -21.47,
    "net_inr": -20803.32
   },
   "2021-03": {
    "trades": 95,
    "sum_r_net": -11.793,
    "net_inr": -11776.91
   },
   "2021-04": {
    "trades": 41,
    "sum_r_net": 4.681,
    "net_inr": 4750.88
   },
   "2021-05": {
    "trades": 117,
    "sum_r_net": 20.895,
    "net_inr": 20825.24
   },
   "2021-06": {
    "trades": 130,
    "sum_r_net": 3.314,
    "net_inr": 2960.27
   },
   "2021-07": {
    "trades": 62,
    "sum_r_net": 3.573,
    "net_inr": 3665.48
   },
   "2021-08": {
    "trades": 69,
    "sum_r_net": -18.879,
    "net_inr": -18836.29
   },
   "2021-09": {
    "trades": 123,
    "sum_r_net": 1.009,
    "net_inr": 1436.22
   },
   "2021-10": {
    "trades": 94,
    "sum_r_net": 3.358,
    "net_inr": 3438.85
   },
   "2021-11": {
    "trades": 63,
    "sum_r_net": -25.433,
    "net_inr": -25292.69
   },
   "2021-12": {
    "trades": 28,
    "sum_r_net": -9.529,
    "net_inr": -9240.54
   },
   "2022-01": {
    "trades": 105,
    "sum_r_net": -39.024,
    "net_inr": -38217.74
   },
   "2022-02": {
    "trades": 36,
    "sum_r_net": -21.243,
    "net_inr": -20108.13
   },
   "2022-03": {
    "trades": 47,
    "sum_r_net": 3.635,
    "net_inr": 3529.96
   },
   "2022-04": {
    "trades": 171,
    "sum_r_net": 18.984,
    "net_inr": 18391.41
   },
   "2022-05": {
    "trades": 12,
    "sum_r_net": -8.408,
    "net_inr": -8192.2
   },
   "2022-06": {
    "trades": 54,
    "sum_r_net": -28.69,
    "net_inr": -28206.21
   },
   "2022-07": {
    "trades": 84,
    "sum_r_net": 9.633,
    "net_inr": 9271.2
   },
   "2022-08": {
    "trades": 135,
    "sum_r_net": -3.408,
    "net_inr": -3273.02
   },
   "2022-09": {
    "trades": 72,
    "sum_r_net": -20.937,
    "net_inr": -20317.88
   },
   "2022-10": {
    "trades": 30,
    "sum_r_net": -0.821,
    "net_inr": -663.53
   },
   "2022-11": {
    "trades": 76,
    "sum_r_net": -8.675,
    "net_inr": -7932.1
   },
   "2022-12": {
    "trades": 54,
    "sum_r_net": -13.786,
    "net_inr": -13111.63
   },
   "2023-01": {
    "trades": 33,
    "sum_r_net": -8.01,
    "net_inr": -7934.14
   },
   "2023-02": {
    "trades": 33,
    "sum_r_net": -10.056,
    "net_inr": -9642.29
   },
   "2023-03": {
    "trades": 34,
    "sum_r_net": -11.272,
    "net_inr": -11143.63
   },
   "2023-04": {
    "trades": 43,
    "sum_r_net": 16.446,
    "net_inr": 16213.08
   },
   "2023-05": {
    "trades": 110,
    "sum_r_net": 13.882,
    "net_inr": 13760.33
   },
   "2023-06": {
    "trades": 76,
    "sum_r_net": 16.152,
    "net_inr": 15990.84
   },
   "2023-07": {
    "trades": 80,
    "sum_r_net": 13.853,
    "net_inr": 13809.44
   },
   "2023-08": {
    "trades": 90,
    "sum_r_net": 0.181,
    "net_inr": 114.73
   },
   "2023-09": {
    "trades": 82,
    "sum_r_net": -27.081,
    "net_inr": -26404.63
   },
   "2023-10": {
    "trades": 31,
    "sum_r_net": -5.105,
    "net_inr": -4949.72
   },
   "2023-11": {
    "trades": 74,
    "sum_r_net": 27.369,
    "net_inr": 26655.54
   },
   "2023-12": {
    "trades": 124,
    "sum_r_net": 18.369,
    "net_inr": 17888.21
   },
   "2024-01": {
    "trades": 122,
    "sum_r_net": -6.048,
    "net_inr": -5336.33
   },
   "2024-02": {
    "trades": 102,
    "sum_r_net": -22.855,
    "net_inr": -22598.36
   },
   "2024-03": {
    "trades": 39,
    "sum_r_net": -15.24,
    "net_inr": -15012.63
   },
   "2024-04": {
    "trades": 146,
    "sum_r_net": 12.975,
    "net_inr": 11855.4
   },
   "2024-05": {
    "trades": 71,
    "sum_r_net": -9.433,
    "net_inr": -9191.79
   },
   "2024-06": {
    "trades": 105,
    "sum_r_net": -20.391,
    "net_inr": -20314.57
   },
   "2024-07": {
    "trades": 141,
    "sum_r_net": 13.691,
    "net_inr": 12684.78
   },
   "2024-08": {
    "trades": 43,
    "sum_r_net": -5.318,
    "net_inr": -5219.27
   },
   "2024-09": {
    "trades": 78,
    "sum_r_net": -4.582,
    "net_inr": -3412.64
   },
   "2024-10": {
    "trades": 43,
    "sum_r_net": -29.266,
    "net_inr": -27995.24
   },
   "2024-11": {
    "trades": 23,
    "sum_r_net": 4.035,
    "net_inr": 3679.03
   },
   "2024-12": {
    "trades": 110,
    "sum_r_net": -40.524,
    "net_inr": -41214.54
   },
   "2025-01": {
    "trades": 17,
    "sum_r_net": -10.015,
    "net_inr": -9354.95
   },
   "2025-02": {
    "trades": 26,
    "sum_r_net": -9.722,
    "net_inr": -9181.16
   },
   "2025-03": {
    "trades": 22,
    "sum_r_net": 12.725,
    "net_inr": 12204.85
   },
   "2025-04": {
    "trades": 101,
    "sum_r_net": -19.861,
    "net_inr": -19397.45
   },
   "2025-05": {
    "trades": 177,
    "sum_r_net": -36.627,
    "net_inr": -36631.66
   },
   "2025-06": {
    "trades": 102,
    "sum_r_net": 11.307,
    "net_inr": 11427.5
   },
   "2025-07": {
    "trades": 51,
    "sum_r_net": -9.495,
    "net_inr": -9578.12
   },
   "2025-08": {
    "trades": 14,
    "sum_r_net": -2.144,
    "net_inr": -2234.11
   },
   "2025-09": {
    "trades": 63,
    "sum_r_net": -0.222,
    "net_inr": -188.92
   },
   "2025-10": {
    "trades": 52,
    "sum_r_net": -2.008,
    "net_inr": -1935.82
   }
  }
 },
 "skipped_entries": {
  "total": 117,
  "by_reason": {
   "below 1 share by risk or capital": 117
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
  "checked": 5085,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 5085,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "bull_flag@1",
  "clean": false,
  "violations_total": 73,
  "by_test": {
   "price scale": 73
  },
  "shown": [
   {
    "test": "price scale",
    "where": "DBREALTY 2023-05-05",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-09-14",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-09-15",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-09-17",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-01-21",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-04-19",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-04-26",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-07-26",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2022-01-10",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2022-04-19",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2022-04-22",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2021-01-21",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2021-03-17",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2021-05-18",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2022-02-08",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2020-11-27",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2020-12-10",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-01-21",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GPPL 2022-11-21",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "IEX 2021-02-23",
    "detail": "signal True on prices as given, False after the change"
   }
  ],
  "cuts": 708,
  "values_compared": 2215038,
  "engine_trades_compared": 55590
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
