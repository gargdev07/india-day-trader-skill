# momentum_12_1@1: revision_development stage

Experiment E00039, 2026-11-05. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 498 | yes |
| average net R | > 0.0 | 0.1525 | yes |
| profit factor (net) | >= 1.1 | 1.415 | yes |

```json
{
 "trades": 498,
 "win_rate": 0.492,
 "avg_r": 0.186,
 "avg_r_net": 0.1525,
 "sum_r_net": 75.95,
 "profit_factor": 1.415,
 "max_drawdown_r": 21.76,
 "net_inr": 71660.0,
 "costs_inr": 15697.14,
 "avg_hold_days": 25.1,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 50,
   "avg_r_net": 0.7006
  },
  "2021": {
   "trades": 114,
   "avg_r_net": 0.1862
  },
  "2022": {
   "trades": 67,
   "avg_r_net": -0.1601
  },
  "2023": {
   "trades": 109,
   "avg_r_net": 0.3332
  },
  "2024": {
   "trades": 112,
   "avg_r_net": -0.0613
  },
  "2025": {
   "trades": 46,
   "avg_r_net": 0.021
  }
 },
 "performance": {
  "trades": 498,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.951,
  "sortino": 2.099,
  "recovery_factor": 3.49,
  "worst_trade_r": -1.3796,
  "tail_loss_5pct_r": -1.1054,
  "worst_month_r": -8.302,
  "round_trips_per_year": 93.3,
  "turnover_inr_per_year": 1378814.0,
  "cost_to_gross_profit": 0.062,
  "cost_to_total_gross": 0.1797,
  "exposure": 0.8014,
  "avg_open_positions": 6.675,
  "max_consecutive_losses": 13,
  "positive_months": 0.4844,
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
    "trades": 7,
    "sum_r_net": 0.431,
    "net_inr": 6.34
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
    "trades": 9,
    "sum_r_net": -1.126,
    "net_inr": -1260.08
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
    "trades": 2,
    "sum_r_net": -2.071,
    "net_inr": -2030.08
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
    "trades": 1,
    "sum_r_net": -1.037,
    "net_inr": -883.0
   },
   "2022-12": {
    "trades": 18,
    "sum_r_net": -4.315,
    "net_inr": -3803.47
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
    "trades": 11,
    "sum_r_net": 6.895,
    "net_inr": 6674.15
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
    "trades": 10,
    "sum_r_net": -1.512,
    "net_inr": -1440.25
   },
   "2024-11": {
    "trades": 9,
    "sum_r_net": -6.099,
    "net_inr": -5816.81
   },
   "2024-12": {
    "trades": 6,
    "sum_r_net": -2.938,
    "net_inr": -2724.44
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
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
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
    "trades": 9,
    "sum_r_net": 2.446,
    "net_inr": 2090.56
   },
   "2025-10": {
    "trades": 6,
    "sum_r_net": 2.281,
    "net_inr": 2023.9
   }
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
