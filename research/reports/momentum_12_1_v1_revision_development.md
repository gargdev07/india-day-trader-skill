# momentum_12_1@1: revision_development stage

Experiment E00116, 2026-11-06. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 513 | yes |
| average net R | > 0.0 | 0.1542 | yes |
| profit factor (net) | >= 1.1 | 1.413 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 513,
 "win_rate": 0.4873,
 "avg_r": 0.1877,
 "avg_r_net": 0.1542,
 "sum_r_net": 79.13,
 "profit_factor": 1.413,
 "max_drawdown_r": 22.34,
 "net_inr": 74919.45,
 "costs_inr": 16179.85,
 "avg_hold_days": 27.5,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 50,
   "avg_r_net": 0.7006
  },
  "2021": {
   "trades": 119,
   "avg_r_net": 0.2152
  },
  "2022": {
   "trades": 70,
   "avg_r_net": -0.1753
  },
  "2023": {
   "trades": 110,
   "avg_r_net": 0.3242
  },
  "2024": {
   "trades": 116,
   "avg_r_net": -0.0272
  },
  "2025": {
   "trades": 48,
   "avg_r_net": -0.0364
  }
 },
 "performance": {
  "trades": 513,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.968,
  "sortino": 2.071,
  "recovery_factor": 3.542,
  "worst_trade_r": -1.6418,
  "tail_loss_5pct_r": -1.1608,
  "worst_month_r": -8.302,
  "round_trips_per_year": 96.1,
  "turnover_inr_per_year": 1421322.0,
  "cost_to_gross_profit": 0.061,
  "cost_to_total_gross": 0.1776,
  "exposure": 0.8917,
  "avg_open_positions": 7.501,
  "max_consecutive_losses": 14,
  "positive_months": 0.5,
  "monthly": {
   "2020-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-08": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-09": {
    "trades": 11,
    "sum_r_net": 12.228,
    "net_inr": 12404.47
   },
   "2020-10": {
    "trades": 11,
    "sum_r_net": 8.234,
    "net_inr": 7736.92
   },
   "2020-11": {
    "trades": 9,
    "sum_r_net": -1.369,
    "net_inr": -1372.19
   },
   "2020-12": {
    "trades": 13,
    "sum_r_net": 10.495,
    "net_inr": 9753.45
   },
   "2021-01": {
    "trades": 8,
    "sum_r_net": 3.361,
    "net_inr": 2533.82
   },
   "2021-02": {
    "trades": 9,
    "sum_r_net": -3.947,
    "net_inr": -4120.15
   },
   "2021-03": {
    "trades": 10,
    "sum_r_net": 7.28,
    "net_inr": 7021.63
   },
   "2021-04": {
    "trades": 10,
    "sum_r_net": 1.79,
    "net_inr": 1824.56
   },
   "2021-05": {
    "trades": 11,
    "sum_r_net": 1.808,
    "net_inr": 1611.14
   },
   "2021-06": {
    "trades": 9,
    "sum_r_net": 6.027,
    "net_inr": 5764.21
   },
   "2021-07": {
    "trades": 8,
    "sum_r_net": 4.845,
    "net_inr": 4667.98
   },
   "2021-08": {
    "trades": 12,
    "sum_r_net": -2.88,
    "net_inr": -2862.84
   },
   "2021-09": {
    "trades": 11,
    "sum_r_net": 5.504,
    "net_inr": 4905.22
   },
   "2021-10": {
    "trades": 7,
    "sum_r_net": 1.613,
    "net_inr": 884.27
   },
   "2021-11": {
    "trades": 10,
    "sum_r_net": 0.435,
    "net_inr": 501.6
   },
   "2021-12": {
    "trades": 10,
    "sum_r_net": -1.816,
    "net_inr": -1940.97
   },
   "2022-01": {
    "trades": 13,
    "sum_r_net": 3.924,
    "net_inr": 3972.86
   },
   "2022-02": {
    "trades": 13,
    "sum_r_net": -3.708,
    "net_inr": -3471.6
   },
   "2022-03": {
    "trades": 3,
    "sum_r_net": -0.802,
    "net_inr": -753.01
   },
   "2022-04": {
    "trades": 3,
    "sum_r_net": -2.143,
    "net_inr": -2102.11
   },
   "2022-05": {
    "trades": 8,
    "sum_r_net": 4.006,
    "net_inr": 3869.17
   },
   "2022-06": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-08": {
    "trades": 2,
    "sum_r_net": -2.075,
    "net_inr": -1797.05
   },
   "2022-09": {
    "trades": 12,
    "sum_r_net": 3.075,
    "net_inr": 2580.04
   },
   "2022-10": {
    "trades": 4,
    "sum_r_net": -0.522,
    "net_inr": -407.01
   },
   "2022-11": {
    "trades": 2,
    "sum_r_net": -0.899,
    "net_inr": -746.15
   },
   "2022-12": {
    "trades": 19,
    "sum_r_net": -5.926,
    "net_inr": -5392.9
   },
   "2023-01": {
    "trades": 4,
    "sum_r_net": -3.279,
    "net_inr": -2821.56
   },
   "2023-02": {
    "trades": 11,
    "sum_r_net": -2.782,
    "net_inr": -2773.67
   },
   "2023-03": {
    "trades": 9,
    "sum_r_net": -3.338,
    "net_inr": -3212.18
   },
   "2023-04": {
    "trades": 7,
    "sum_r_net": 1.565,
    "net_inr": 1544.06
   },
   "2023-05": {
    "trades": 1,
    "sum_r_net": -1.044,
    "net_inr": -989.42
   },
   "2023-06": {
    "trades": 10,
    "sum_r_net": 11.216,
    "net_inr": 10986.79
   },
   "2023-07": {
    "trades": 10,
    "sum_r_net": 6.01,
    "net_inr": 6043.94
   },
   "2023-08": {
    "trades": 10,
    "sum_r_net": 12.638,
    "net_inr": 12284.82
   },
   "2023-09": {
    "trades": 13,
    "sum_r_net": -0.569,
    "net_inr": -565.77
   },
   "2023-10": {
    "trades": 8,
    "sum_r_net": 2.057,
    "net_inr": 2161.42
   },
   "2023-11": {
    "trades": 7,
    "sum_r_net": 3.109,
    "net_inr": 3041.35
   },
   "2023-12": {
    "trades": 12,
    "sum_r_net": 6.244,
    "net_inr": 6048.24
   },
   "2024-01": {
    "trades": 9,
    "sum_r_net": 3.664,
    "net_inr": 3726.92
   },
   "2024-02": {
    "trades": 15,
    "sum_r_net": 5.919,
    "net_inr": 5907.82
   },
   "2024-03": {
    "trades": 13,
    "sum_r_net": -8.302,
    "net_inr": -8036.68
   },
   "2024-04": {
    "trades": 2,
    "sum_r_net": 0.082,
    "net_inr": 73.85
   },
   "2024-05": {
    "trades": 15,
    "sum_r_net": -1.608,
    "net_inr": -1598.3
   },
   "2024-06": {
    "trades": 9,
    "sum_r_net": 0.853,
    "net_inr": 506.76
   },
   "2024-07": {
    "trades": 6,
    "sum_r_net": -2.271,
    "net_inr": -2246.95
   },
   "2024-08": {
    "trades": 10,
    "sum_r_net": 8.35,
    "net_inr": 8370.46
   },
   "2024-09": {
    "trades": 11,
    "sum_r_net": -0.969,
    "net_inr": -1668.88
   },
   "2024-10": {
    "trades": 11,
    "sum_r_net": 4.815,
    "net_inr": 4867.36
   },
   "2024-11": {
    "trades": 9,
    "sum_r_net": -6.099,
    "net_inr": -5816.81
   },
   "2024-12": {
    "trades": 8,
    "sum_r_net": -4.392,
    "net_inr": -3987.95
   },
   "2025-01": {
    "trades": 6,
    "sum_r_net": 1.633,
    "net_inr": 1445.19
   },
   "2025-02": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-03": {
    "trades": 1,
    "sum_r_net": -1.166,
    "net_inr": -1144.34
   },
   "2025-04": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-05": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-06": {
    "trades": 12,
    "sum_r_net": 0.632,
    "net_inr": 392.7
   },
   "2025-07": {
    "trades": 12,
    "sum_r_net": -4.32,
    "net_inr": -4138.07
   },
   "2025-08": {
    "trades": 7,
    "sum_r_net": -0.074,
    "net_inr": 46.31
   },
   "2025-09": {
    "trades": 10,
    "sum_r_net": 0.804,
    "net_inr": 453.82
   },
   "2025-10": {
    "trades": 7,
    "sum_r_net": 1.21,
    "net_inr": 952.86
   }
  }
 },
 "look_ahead_audit": {
  "strategy": "momentum_12_1@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 10,
  "values_compared": 2913418,
  "engine_trades_compared": 5554
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
