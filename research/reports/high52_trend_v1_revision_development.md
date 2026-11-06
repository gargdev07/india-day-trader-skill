# high52_trend@1: revision_development stage

Experiment E00115, 2026-11-06. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 2885 | yes |
| average net R | > 0.0 | 0.1122 | yes |
| profit factor (net) | >= 1.1 | 1.304 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 2885,
 "win_rate": 0.3577,
 "avg_r": 0.1697,
 "avg_r_net": 0.1122,
 "sum_r_net": 323.59,
 "profit_factor": 1.304,
 "max_drawdown_r": 127.55,
 "net_inr": 348784.49,
 "costs_inr": 122010.44,
 "avg_hold_days": 22.7,
 "data_ended": 2,
 "by_year": {
  "2020": {
   "trades": 284,
   "avg_r_net": 0.3786
  },
  "2021": {
   "trades": 728,
   "avg_r_net": 0.169
  },
  "2022": {
   "trades": 255,
   "avg_r_net": -0.1934
  },
  "2023": {
   "trades": 670,
   "avg_r_net": 0.3556
  },
  "2024": {
   "trades": 760,
   "avg_r_net": -0.0801
  },
  "2025": {
   "trades": 188,
   "avg_r_net": -0.1861
  }
 },
 "performance": {
  "trades": 2885,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.92,
  "sortino": 2.599,
  "recovery_factor": 2.537,
  "worst_trade_r": -3.7247,
  "tail_loss_5pct_r": -1.2909,
  "worst_month_r": -22.317,
  "round_trips_per_year": 540.7,
  "turnover_inr_per_year": 13301482.0,
  "cost_to_gross_profit": 0.0903,
  "cost_to_total_gross": 0.2592,
  "exposure": 0.9348,
  "avg_open_positions": 35.029,
  "max_consecutive_losses": 25,
  "positive_months": 0.4844,
  "monthly": {
   "2020-07": {
    "trades": 5,
    "sum_r_net": -2.671,
    "net_inr": -2572.54
   },
   "2020-08": {
    "trades": 37,
    "sum_r_net": 4.259,
    "net_inr": 4205.33
   },
   "2020-09": {
    "trades": 58,
    "sum_r_net": 23.605,
    "net_inr": 22984.81
   },
   "2020-10": {
    "trades": 45,
    "sum_r_net": 6.215,
    "net_inr": 6320.58
   },
   "2020-11": {
    "trades": 20,
    "sum_r_net": 0.976,
    "net_inr": 1026.87
   },
   "2020-12": {
    "trades": 59,
    "sum_r_net": 3.212,
    "net_inr": 3492.29
   },
   "2021-01": {
    "trades": 99,
    "sum_r_net": 26.262,
    "net_inr": 24438.89
   },
   "2021-02": {
    "trades": 54,
    "sum_r_net": 21.606,
    "net_inr": 20833.47
   },
   "2021-03": {
    "trades": 89,
    "sum_r_net": 32.129,
    "net_inr": 31109.05
   },
   "2021-04": {
    "trades": 38,
    "sum_r_net": 2.523,
    "net_inr": 3046.07
   },
   "2021-05": {
    "trades": 41,
    "sum_r_net": 22.315,
    "net_inr": 22834.95
   },
   "2021-06": {
    "trades": 64,
    "sum_r_net": 18.779,
    "net_inr": 17790.65
   },
   "2021-07": {
    "trades": 66,
    "sum_r_net": 20.103,
    "net_inr": 19236.44
   },
   "2021-08": {
    "trades": 68,
    "sum_r_net": 7.986,
    "net_inr": 6573.94
   },
   "2021-09": {
    "trades": 82,
    "sum_r_net": 26.607,
    "net_inr": 24391.87
   },
   "2021-10": {
    "trades": 94,
    "sum_r_net": 15.151,
    "net_inr": 14998.09
   },
   "2021-11": {
    "trades": 61,
    "sum_r_net": 2.925,
    "net_inr": 4768.58
   },
   "2021-12": {
    "trades": 16,
    "sum_r_net": -3.134,
    "net_inr": -2712.95
   },
   "2022-01": {
    "trades": 34,
    "sum_r_net": -14.882,
    "net_inr": -13460.23
   },
   "2022-02": {
    "trades": 20,
    "sum_r_net": -7.673,
    "net_inr": -7483.08
   },
   "2022-03": {
    "trades": 2,
    "sum_r_net": -1.879,
    "net_inr": -1619.31
   },
   "2022-04": {
    "trades": 40,
    "sum_r_net": -10.602,
    "net_inr": -10376.18
   },
   "2022-05": {
    "trades": 12,
    "sum_r_net": 9.216,
    "net_inr": 8058.63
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
    "trades": 15,
    "sum_r_net": -8.428,
    "net_inr": -7266.33
   },
   "2022-09": {
    "trades": 53,
    "sum_r_net": 8.965,
    "net_inr": 8699.28
   },
   "2022-10": {
    "trades": 14,
    "sum_r_net": -3.11,
    "net_inr": -41.9
   },
   "2022-11": {
    "trades": 36,
    "sum_r_net": -12.57,
    "net_inr": -11411.44
   },
   "2022-12": {
    "trades": 39,
    "sum_r_net": -5.679,
    "net_inr": -5390.02
   },
   "2023-01": {
    "trades": 19,
    "sum_r_net": -9.202,
    "net_inr": -8886.52
   },
   "2023-02": {
    "trades": 12,
    "sum_r_net": -5.991,
    "net_inr": -5791.93
   },
   "2023-03": {
    "trades": 15,
    "sum_r_net": -3.691,
    "net_inr": -3677.99
   },
   "2023-04": {
    "trades": 10,
    "sum_r_net": -4.279,
    "net_inr": -4081.88
   },
   "2023-05": {
    "trades": 31,
    "sum_r_net": -3.394,
    "net_inr": -3014.77
   },
   "2023-06": {
    "trades": 52,
    "sum_r_net": 28.912,
    "net_inr": 28069.45
   },
   "2023-07": {
    "trades": 71,
    "sum_r_net": 12.754,
    "net_inr": 12640.15
   },
   "2023-08": {
    "trades": 87,
    "sum_r_net": 18.163,
    "net_inr": 18604.43
   },
   "2023-09": {
    "trades": 93,
    "sum_r_net": 21.057,
    "net_inr": 20483.19
   },
   "2023-10": {
    "trades": 73,
    "sum_r_net": -16.924,
    "net_inr": -15664.92
   },
   "2023-11": {
    "trades": 29,
    "sum_r_net": 7.499,
    "net_inr": 7521.99
   },
   "2023-12": {
    "trades": 80,
    "sum_r_net": 15.647,
    "net_inr": 15082.62
   },
   "2024-01": {
    "trades": 122,
    "sum_r_net": 90.129,
    "net_inr": 87966.59
   },
   "2024-02": {
    "trades": 118,
    "sum_r_net": 69.666,
    "net_inr": 67095.27
   },
   "2024-03": {
    "trades": 71,
    "sum_r_net": 7.801,
    "net_inr": 7729.34
   },
   "2024-04": {
    "trades": 35,
    "sum_r_net": -7.634,
    "net_inr": -7312.02
   },
   "2024-05": {
    "trades": 88,
    "sum_r_net": -5.749,
    "net_inr": -7225.75
   },
   "2024-06": {
    "trades": 81,
    "sum_r_net": -22.317,
    "net_inr": -22936.21
   },
   "2024-07": {
    "trades": 92,
    "sum_r_net": 5.628,
    "net_inr": 3981.03
   },
   "2024-08": {
    "trades": 60,
    "sum_r_net": -5.784,
    "net_inr": -4484.61
   },
   "2024-09": {
    "trades": 55,
    "sum_r_net": 14.509,
    "net_inr": 13634.06
   },
   "2024-10": {
    "trades": 78,
    "sum_r_net": -18.992,
    "net_inr": -15504.99
   },
   "2024-11": {
    "trades": 22,
    "sum_r_net": -2.643,
    "net_inr": 1926.87
   },
   "2024-12": {
    "trades": 33,
    "sum_r_net": -11.713,
    "net_inr": -8609.42
   },
   "2025-01": {
    "trades": 17,
    "sum_r_net": -2.045,
    "net_inr": -1687.14
   },
   "2025-02": {
    "trades": 1,
    "sum_r_net": 0.847,
    "net_inr": 787.8
   },
   "2025-03": {
    "trades": 1,
    "sum_r_net": -3.235,
    "net_inr": -3199.07
   },
   "2025-04": {
    "trades": 4,
    "sum_r_net": -4.65,
    "net_inr": -2582.96
   },
   "2025-05": {
    "trades": 22,
    "sum_r_net": -15.665,
    "net_inr": -7458.54
   },
   "2025-06": {
    "trades": 24,
    "sum_r_net": -10.769,
    "net_inr": -8063.62
   },
   "2025-07": {
    "trades": 37,
    "sum_r_net": -8.838,
    "net_inr": -3477.21
   },
   "2025-08": {
    "trades": 23,
    "sum_r_net": -9.027,
    "net_inr": -2162.25
   },
   "2025-09": {
    "trades": 31,
    "sum_r_net": -9.362,
    "net_inr": -756.54
   },
   "2025-10": {
    "trades": 37,
    "sum_r_net": 30.678,
    "net_inr": 17364.23
   }
  }
 },
 "look_ahead_audit": {
  "strategy": "high52_trend@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 2202,
  "values_compared": 6201381,
  "engine_trades_compared": 32092
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
