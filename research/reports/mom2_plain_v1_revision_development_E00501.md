# mom2_plain@1: revision_development stage

Experiment E00501, 2026-12-13. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 326 | yes |
| average net R | > 0.0 | 1.2769 | yes |
| profit factor (net) | >= 1.1 | 3.325 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 326,
 "win_rate": 0.5736,
 "avg_r": 1.3168,
 "avg_r_net": 1.2769,
 "sum_r_net": 416.29,
 "profit_factor": 3.325,
 "max_drawdown_r": 42.95,
 "net_inr": 404872.63,
 "costs_inr": 12366.16,
 "avg_hold_days": 85.9,
 "data_ended": 14,
 "by_year": {
  "2020": {
   "trades": 35,
   "avg_r_net": 3.506
  },
  "2021": {
   "trades": 62,
   "avg_r_net": 1.636
  },
  "2022": {
   "trades": 68,
   "avg_r_net": 0.3645
  },
  "2023": {
   "trades": 59,
   "avg_r_net": 2.3393
  },
  "2024": {
   "trades": 45,
   "avg_r_net": 0.3164
  },
  "2025": {
   "trades": 57,
   "avg_r_net": 0.2649
  }
 },
 "performance": {
  "trades": 326,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 1.605,
  "sortino": 5.363,
  "recovery_factor": 9.692,
  "worst_trade_r": -7.0729,
  "tail_loss_5pct_r": -3.9605,
  "worst_month_r": -27.38,
  "round_trips_per_year": 61.1,
  "turnover_inr_per_year": 1242501.0,
  "cost_to_gross_profit": 0.0212,
  "cost_to_total_gross": 0.0296,
  "exposure": 0.9995,
  "avg_open_positions": 14.528,
  "max_consecutive_losses": 8,
  "positive_months": 0.6719,
  "monthly": {
   "2020-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-08": {
    "trades": 5,
    "sum_r_net": 3.998,
    "net_inr": 3922.21
   },
   "2020-09": {
    "trades": 5,
    "sum_r_net": 2.22,
    "net_inr": 1981.86
   },
   "2020-10": {
    "trades": 4,
    "sum_r_net": 0.671,
    "net_inr": 657.06
   },
   "2020-11": {
    "trades": 2,
    "sum_r_net": -0.475,
    "net_inr": -470.96
   },
   "2020-12": {
    "trades": 4,
    "sum_r_net": 5.666,
    "net_inr": 5628.13
   },
   "2021-01": {
    "trades": 5,
    "sum_r_net": -0.382,
    "net_inr": -295.92
   },
   "2021-02": {
    "trades": 4,
    "sum_r_net": 0.029,
    "net_inr": 53.12
   },
   "2021-03": {
    "trades": 5,
    "sum_r_net": 45.597,
    "net_inr": 44502.2
   },
   "2021-04": {
    "trades": 5,
    "sum_r_net": 7.085,
    "net_inr": 6408.16
   },
   "2021-05": {
    "trades": 5,
    "sum_r_net": 19.218,
    "net_inr": 18681.76
   },
   "2021-06": {
    "trades": 5,
    "sum_r_net": 0.571,
    "net_inr": 471.49
   },
   "2021-07": {
    "trades": 7,
    "sum_r_net": 49.994,
    "net_inr": 49373.64
   },
   "2021-08": {
    "trades": 3,
    "sum_r_net": 27.233,
    "net_inr": 26087.39
   },
   "2021-09": {
    "trades": 4,
    "sum_r_net": -0.411,
    "net_inr": -380.38
   },
   "2021-10": {
    "trades": 8,
    "sum_r_net": -0.169,
    "net_inr": -455.05
   },
   "2021-11": {
    "trades": 5,
    "sum_r_net": 12.951,
    "net_inr": 12846.55
   },
   "2021-12": {
    "trades": 6,
    "sum_r_net": -7.936,
    "net_inr": -7845.31
   },
   "2022-01": {
    "trades": 6,
    "sum_r_net": 0.887,
    "net_inr": 872.55
   },
   "2022-02": {
    "trades": 6,
    "sum_r_net": 16.307,
    "net_inr": 13246.52
   },
   "2022-03": {
    "trades": 6,
    "sum_r_net": 7.004,
    "net_inr": 6588.5
   },
   "2022-04": {
    "trades": 5,
    "sum_r_net": 1.845,
    "net_inr": 1159.97
   },
   "2022-05": {
    "trades": 4,
    "sum_r_net": 0.034,
    "net_inr": -59.18
   },
   "2022-06": {
    "trades": 5,
    "sum_r_net": -1.685,
    "net_inr": -2356.28
   },
   "2022-07": {
    "trades": 6,
    "sum_r_net": -4.671,
    "net_inr": -4618.74
   },
   "2022-08": {
    "trades": 7,
    "sum_r_net": -0.565,
    "net_inr": -699.62
   },
   "2022-09": {
    "trades": 5,
    "sum_r_net": 4.788,
    "net_inr": 4604.95
   },
   "2022-10": {
    "trades": 8,
    "sum_r_net": -3.563,
    "net_inr": -3487.97
   },
   "2022-11": {
    "trades": 6,
    "sum_r_net": 1.821,
    "net_inr": 1745.5
   },
   "2022-12": {
    "trades": 5,
    "sum_r_net": -1.565,
    "net_inr": -1518.88
   },
   "2023-01": {
    "trades": 4,
    "sum_r_net": -2.079,
    "net_inr": -2060.01
   },
   "2023-02": {
    "trades": 4,
    "sum_r_net": 40.161,
    "net_inr": 40278.5
   },
   "2023-03": {
    "trades": 6,
    "sum_r_net": -12.468,
    "net_inr": -12197.49
   },
   "2023-04": {
    "trades": 6,
    "sum_r_net": -3.357,
    "net_inr": -3141.97
   },
   "2023-05": {
    "trades": 4,
    "sum_r_net": 1.349,
    "net_inr": 1303.95
   },
   "2023-06": {
    "trades": 5,
    "sum_r_net": 7.525,
    "net_inr": 6865.6
   },
   "2023-07": {
    "trades": 3,
    "sum_r_net": 1.47,
    "net_inr": 1502.99
   },
   "2023-08": {
    "trades": 5,
    "sum_r_net": 16.913,
    "net_inr": 16703.69
   },
   "2023-09": {
    "trades": 7,
    "sum_r_net": 8.672,
    "net_inr": 8579.05
   },
   "2023-10": {
    "trades": 7,
    "sum_r_net": 6.415,
    "net_inr": 6336.79
   },
   "2023-11": {
    "trades": 4,
    "sum_r_net": -2.814,
    "net_inr": -2750.76
   },
   "2023-12": {
    "trades": 4,
    "sum_r_net": 8.98,
    "net_inr": 8868.46
   },
   "2024-01": {
    "trades": 3,
    "sum_r_net": 3.748,
    "net_inr": 3471.78
   },
   "2024-02": {
    "trades": 5,
    "sum_r_net": 54.634,
    "net_inr": 54212.63
   },
   "2024-03": {
    "trades": 5,
    "sum_r_net": 30.082,
    "net_inr": 29796.99
   },
   "2024-04": {
    "trades": 2,
    "sum_r_net": 3.272,
    "net_inr": 3139.98
   },
   "2024-05": {
    "trades": 3,
    "sum_r_net": 9.891,
    "net_inr": 9861.69
   },
   "2024-06": {
    "trades": 3,
    "sum_r_net": 23.067,
    "net_inr": 23000.0
   },
   "2024-07": {
    "trades": 4,
    "sum_r_net": -0.425,
    "net_inr": -513.15
   },
   "2024-08": {
    "trades": 5,
    "sum_r_net": 15.476,
    "net_inr": 15412.33
   },
   "2024-09": {
    "trades": 2,
    "sum_r_net": 0.454,
    "net_inr": -77.4
   },
   "2024-10": {
    "trades": 6,
    "sum_r_net": 19.106,
    "net_inr": 18710.23
   },
   "2024-11": {
    "trades": 5,
    "sum_r_net": 5.301,
    "net_inr": 5423.31
   },
   "2024-12": {
    "trades": 3,
    "sum_r_net": -2.366,
    "net_inr": -2251.18
   },
   "2025-01": {
    "trades": 6,
    "sum_r_net": -4.803,
    "net_inr": -4478.79
   },
   "2025-02": {
    "trades": 7,
    "sum_r_net": -8.291,
    "net_inr": -7865.84
   },
   "2025-03": {
    "trades": 10,
    "sum_r_net": -27.38,
    "net_inr": -23036.54
   },
   "2025-04": {
    "trades": 7,
    "sum_r_net": 3.675,
    "net_inr": 2564.11
   },
   "2025-05": {
    "trades": 6,
    "sum_r_net": 3.499,
    "net_inr": 2775.97
   },
   "2025-06": {
    "trades": 4,
    "sum_r_net": 8.179,
    "net_inr": 7000.28
   },
   "2025-07": {
    "trades": 5,
    "sum_r_net": 3.197,
    "net_inr": 2471.89
   },
   "2025-08": {
    "trades": 4,
    "sum_r_net": -0.056,
    "net_inr": -258.63
   },
   "2025-09": {
    "trades": 4,
    "sum_r_net": 3.54,
    "net_inr": 3615.52
   },
   "2025-10": {
    "trades": 17,
    "sum_r_net": 15.227,
    "net_inr": 14965.38
   }
  }
 },
 "skipped_entries": {
  "total": 8,
  "by_reason": {
   "below 1 share by risk or capital": 8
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
  "checked": 326,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 326,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "mom2_plain@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 10,
  "values_compared": 2880487,
  "engine_trades_compared": 3210
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
