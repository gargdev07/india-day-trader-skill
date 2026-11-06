# opt_monthly_condor@1: revision_development stage

Experiment E00121, 2026-11-06. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 68 | **no** |
| average net R | > 0.0 | -0.048 | **no** |
| profit factor (net) | >= 1.1 | 0.746 | **no** |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 68,
 "win_rate": 0.7059,
 "avg_r": -0.0191,
 "avg_r_net": -0.048,
 "sum_r_net": -3.26,
 "profit_factor": 0.746,
 "max_drawdown_r": 5.7,
 "net_inr": -12017.76,
 "costs_inr": 14024.71,
 "avg_hold_days": 18.6,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 11,
   "avg_r_net": -0.0177
  },
  "2021": {
   "trades": 12,
   "avg_r_net": -0.0932
  },
  "2022": {
   "trades": 12,
   "avg_r_net": -0.1515
  },
  "2023": {
   "trades": 12,
   "avg_r_net": -0.098
  },
  "2024": {
   "trades": 11,
   "avg_r_net": 0.1093
  },
  "2025": {
   "trades": 10,
   "avg_r_net": -0.0157
  }
 },
 "performance": {
  "trades": 68,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.41,
  "sortino": -0.455,
  "recovery_factor": -0.572,
  "worst_trade_r": -1.1561,
  "tail_loss_5pct_r": -0.9953,
  "worst_month_r": -1.156,
  "round_trips_per_year": 12.7,
  "turnover_inr_per_year": 243732.0,
  "cost_to_gross_profit": 0.1435,
  "cost_to_total_gross": 6.9881,
  "exposure": 0.6491,
  "avg_open_positions": 0.684,
  "max_consecutive_losses": 2,
  "positive_months": 0.6875,
  "monthly": {
   "2020-07": {
    "trades": 2,
    "sum_r_net": 0.428,
    "net_inr": 5332.15
   },
   "2020-08": {
    "trades": 2,
    "sum_r_net": 0.473,
    "net_inr": 6366.47
   },
   "2020-09": {
    "trades": 2,
    "sum_r_net": 0.278,
    "net_inr": 2759.28
   },
   "2020-10": {
    "trades": 2,
    "sum_r_net": -0.071,
    "net_inr": -3216.19
   },
   "2020-11": {
    "trades": 1,
    "sum_r_net": -0.646,
    "net_inr": -5855.6
   },
   "2020-12": {
    "trades": 1,
    "sum_r_net": -0.849,
    "net_inr": -6133.99
   },
   "2021-01": {
    "trades": 1,
    "sum_r_net": 0.191,
    "net_inr": 1374.52
   },
   "2021-02": {
    "trades": 1,
    "sum_r_net": -0.886,
    "net_inr": -8983.53
   },
   "2021-03": {
    "trades": 1,
    "sum_r_net": 0.181,
    "net_inr": 1447.11
   },
   "2021-04": {
    "trades": 1,
    "sum_r_net": 0.137,
    "net_inr": 1366.26
   },
   "2021-05": {
    "trades": 1,
    "sum_r_net": 0.101,
    "net_inr": 1052.33
   },
   "2021-06": {
    "trades": 1,
    "sum_r_net": 0.213,
    "net_inr": 1495.26
   },
   "2021-07": {
    "trades": 1,
    "sum_r_net": 0.171,
    "net_inr": 833.08
   },
   "2021-08": {
    "trades": 1,
    "sum_r_net": -0.783,
    "net_inr": -4996.19
   },
   "2021-09": {
    "trades": 1,
    "sum_r_net": -0.139,
    "net_inr": -625.08
   },
   "2021-10": {
    "trades": 1,
    "sum_r_net": 0.212,
    "net_inr": 1224.2
   },
   "2021-11": {
    "trades": 1,
    "sum_r_net": 0.138,
    "net_inr": 858.16
   },
   "2021-12": {
    "trades": 1,
    "sum_r_net": 0.313,
    "net_inr": 1815.95
   },
   "2022-01": {
    "trades": 1,
    "sum_r_net": -0.778,
    "net_inr": -5983.9
   },
   "2022-02": {
    "trades": 1,
    "sum_r_net": 0.022,
    "net_inr": 209.33
   },
   "2022-03": {
    "trades": 1,
    "sum_r_net": 0.205,
    "net_inr": 2250.21
   },
   "2022-04": {
    "trades": 1,
    "sum_r_net": 0.096,
    "net_inr": 944.97
   },
   "2022-05": {
    "trades": 1,
    "sum_r_net": -0.428,
    "net_inr": -3603.12
   },
   "2022-06": {
    "trades": 1,
    "sum_r_net": -0.591,
    "net_inr": -4862.51
   },
   "2022-07": {
    "trades": 1,
    "sum_r_net": 0.161,
    "net_inr": 1504.97
   },
   "2022-08": {
    "trades": 1,
    "sum_r_net": -0.853,
    "net_inr": -5636.84
   },
   "2022-09": {
    "trades": 1,
    "sum_r_net": 0.238,
    "net_inr": 1628.12
   },
   "2022-10": {
    "trades": 1,
    "sum_r_net": -0.081,
    "net_inr": -729.9
   },
   "2022-11": {
    "trades": 1,
    "sum_r_net": 0.294,
    "net_inr": 1844.85
   },
   "2022-12": {
    "trades": 1,
    "sum_r_net": -1.034,
    "net_inr": -5078.59
   },
   "2023-01": {
    "trades": 1,
    "sum_r_net": 0.15,
    "net_inr": 925.4
   },
   "2023-02": {
    "trades": 1,
    "sum_r_net": 0.312,
    "net_inr": 2045.22
   },
   "2023-03": {
    "trades": 1,
    "sum_r_net": -0.441,
    "net_inr": -1761.55
   },
   "2023-04": {
    "trades": 1,
    "sum_r_net": 0.142,
    "net_inr": 778.9
   },
   "2023-05": {
    "trades": 1,
    "sum_r_net": 0.247,
    "net_inr": 941.66
   },
   "2023-06": {
    "trades": 1,
    "sum_r_net": 0.255,
    "net_inr": 839.91
   },
   "2023-07": {
    "trades": 1,
    "sum_r_net": -0.313,
    "net_inr": -1398.23
   },
   "2023-08": {
    "trades": 1,
    "sum_r_net": 0.083,
    "net_inr": 315.73
   },
   "2023-09": {
    "trades": 1,
    "sum_r_net": 0.216,
    "net_inr": 984.88
   },
   "2023-10": {
    "trades": 1,
    "sum_r_net": 0.075,
    "net_inr": 442.67
   },
   "2023-11": {
    "trades": 1,
    "sum_r_net": -0.81,
    "net_inr": -3728.7
   },
   "2023-12": {
    "trades": 1,
    "sum_r_net": -1.156,
    "net_inr": -5348.36
   },
   "2024-01": {
    "trades": 1,
    "sum_r_net": 0.214,
    "net_inr": 1291.27
   },
   "2024-02": {
    "trades": 1,
    "sum_r_net": 0.245,
    "net_inr": 1377.96
   },
   "2024-03": {
    "trades": 1,
    "sum_r_net": 0.248,
    "net_inr": 1361.94
   },
   "2024-04": {
    "trades": 1,
    "sum_r_net": 0.223,
    "net_inr": 1285.19
   },
   "2024-05": {
    "trades": 1,
    "sum_r_net": 0.187,
    "net_inr": 901.87
   },
   "2024-06": {
    "trades": 1,
    "sum_r_net": 0.151,
    "net_inr": 1384.57
   },
   "2024-07": {
    "trades": 1,
    "sum_r_net": 0.273,
    "net_inr": 1446.78
   },
   "2024-08": {
    "trades": 1,
    "sum_r_net": 0.177,
    "net_inr": 1202.44
   },
   "2024-09": {
    "trades": 1,
    "sum_r_net": 0.188,
    "net_inr": 977.59
   },
   "2024-10": {
    "trades": 1,
    "sum_r_net": -0.904,
    "net_inr": -5561.23
   },
   "2024-11": {
    "trades": 1,
    "sum_r_net": 0.13,
    "net_inr": 975.06
   },
   "2024-12": {
    "trades": 1,
    "sum_r_net": 0.286,
    "net_inr": 1737.92
   },
   "2025-01": {
    "trades": 1,
    "sum_r_net": -0.689,
    "net_inr": -4108.0
   },
   "2025-02": {
    "trades": 1,
    "sum_r_net": 0.222,
    "net_inr": 5315.32
   },
   "2025-03": {
    "trades": 1,
    "sum_r_net": 0.276,
    "net_inr": 4148.77
   },
   "2025-04": {
    "trades": 1,
    "sum_r_net": -0.438,
    "net_inr": -10107.71
   },
   "2025-05": {
    "trades": 1,
    "sum_r_net": 0.176,
    "net_inr": 4668.67
   },
   "2025-06": {
    "trades": 1,
    "sum_r_net": 0.208,
    "net_inr": 4984.33
   },
   "2025-07": {
    "trades": 1,
    "sum_r_net": 0.193,
    "net_inr": 3754.65
   },
   "2025-08": {
    "trades": 1,
    "sum_r_net": 0.227,
    "net_inr": 3439.18
   },
   "2025-09": {
    "trades": 1,
    "sum_r_net": 0.253,
    "net_inr": 4006.39
   },
   "2025-10": {
    "trades": 1,
    "sum_r_net": -0.584,
    "net_inr": -10140.03
   }
  }
 },
 "unfilled_attempts": 0,
 "stale_legs": 0,
 "look_ahead_audit": {
  "strategy": "opt_monthly_condor@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 40,
  "values_compared": 40,
  "engine_trades_compared": 718
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
