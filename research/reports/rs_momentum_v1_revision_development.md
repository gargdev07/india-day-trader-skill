# rs_momentum@1: revision_development stage

Experiment E00048, 2026-11-05. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 490 | yes |
| average net R | > 0.0 | 0.1135 | yes |
| profit factor (net) | >= 1.1 | 1.322 | yes |

```json
{
 "trades": 490,
 "win_rate": 0.4918,
 "avg_r": 0.1459,
 "avg_r_net": 0.1135,
 "sum_r_net": 55.61,
 "profit_factor": 1.322,
 "max_drawdown_r": 16.45,
 "net_inr": 55058.8,
 "costs_inr": 15003.31,
 "avg_hold_days": 25.6,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 50,
   "avg_r_net": 0.2356
  },
  "2021": {
   "trades": 111,
   "avg_r_net": 0.1783
  },
  "2022": {
   "trades": 67,
   "avg_r_net": -0.0232
  },
  "2023": {
   "trades": 108,
   "avg_r_net": 0.2786
  },
  "2024": {
   "trades": 114,
   "avg_r_net": -0.0191
  },
  "2025": {
   "trades": 40,
   "avg_r_net": -0.058
  }
 },
 "performance": {
  "trades": 490,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.795,
  "sortino": 1.427,
  "recovery_factor": 3.38,
  "worst_trade_r": -1.3796,
  "tail_loss_5pct_r": -1.089,
  "worst_month_r": -10.161,
  "round_trips_per_year": 91.8,
  "turnover_inr_per_year": 1285578.0,
  "cost_to_gross_profit": 0.0662,
  "cost_to_total_gross": 0.2141,
  "exposure": 0.8117,
  "avg_open_positions": 6.69,
  "max_consecutive_losses": 13,
  "positive_months": 0.4688,
  "monthly": {
   "2020-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-08": {
    "trades": 1,
    "sum_r_net": -1.033,
    "net_inr": -1014.22
   },
   "2020-09": {
    "trades": 9,
    "sum_r_net": 4.07,
    "net_inr": 3976.47
   },
   "2020-10": {
    "trades": 13,
    "sum_r_net": 4.126,
    "net_inr": 4056.7
   },
   "2020-11": {
    "trades": 9,
    "sum_r_net": -1.173,
    "net_inr": -1191.01
   },
   "2020-12": {
    "trades": 11,
    "sum_r_net": 3.873,
    "net_inr": 3676.29
   },
   "2021-01": {
    "trades": 9,
    "sum_r_net": -0.149,
    "net_inr": -189.54
   },
   "2021-02": {
    "trades": 8,
    "sum_r_net": -0.983,
    "net_inr": -1002.98
   },
   "2021-03": {
    "trades": 12,
    "sum_r_net": 8.762,
    "net_inr": 8840.91
   },
   "2021-04": {
    "trades": 8,
    "sum_r_net": 0.733,
    "net_inr": 578.21
   },
   "2021-05": {
    "trades": 11,
    "sum_r_net": 6.38,
    "net_inr": 6127.95
   },
   "2021-06": {
    "trades": 10,
    "sum_r_net": 5.491,
    "net_inr": 5279.46
   },
   "2021-07": {
    "trades": 7,
    "sum_r_net": -1.82,
    "net_inr": -1767.79
   },
   "2021-08": {
    "trades": 9,
    "sum_r_net": 2.384,
    "net_inr": 2280.19
   },
   "2021-09": {
    "trades": 9,
    "sum_r_net": -3.262,
    "net_inr": -2827.78
   },
   "2021-10": {
    "trades": 10,
    "sum_r_net": 0.881,
    "net_inr": 885.43
   },
   "2021-11": {
    "trades": 6,
    "sum_r_net": 1.298,
    "net_inr": 1116.61
   },
   "2021-12": {
    "trades": 11,
    "sum_r_net": -3.553,
    "net_inr": -3256.17
   },
   "2022-01": {
    "trades": 10,
    "sum_r_net": 3.482,
    "net_inr": 3457.17
   },
   "2022-02": {
    "trades": 14,
    "sum_r_net": -5.277,
    "net_inr": -5057.44
   },
   "2022-03": {
    "trades": 3,
    "sum_r_net": -0.478,
    "net_inr": -414.35
   },
   "2022-04": {
    "trades": 2,
    "sum_r_net": -2.061,
    "net_inr": -2050.39
   },
   "2022-05": {
    "trades": 7,
    "sum_r_net": 1.55,
    "net_inr": 1460.1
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
    "sum_r_net": -2.084,
    "net_inr": -1809.4
   },
   "2022-09": {
    "trades": 11,
    "sum_r_net": 4.253,
    "net_inr": 3750.77
   },
   "2022-10": {
    "trades": 6,
    "sum_r_net": 1.611,
    "net_inr": 1513.17
   },
   "2022-11": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-12": {
    "trades": 17,
    "sum_r_net": 1.128,
    "net_inr": 1227.97
   },
   "2023-01": {
    "trades": 6,
    "sum_r_net": -1.224,
    "net_inr": -1201.98
   },
   "2023-02": {
    "trades": 12,
    "sum_r_net": -5.292,
    "net_inr": -5214.26
   },
   "2023-03": {
    "trades": 7,
    "sum_r_net": -1.084,
    "net_inr": -1025.41
   },
   "2023-04": {
    "trades": 8,
    "sum_r_net": 1.501,
    "net_inr": 1334.28
   },
   "2023-05": {
    "trades": 2,
    "sum_r_net": -2.088,
    "net_inr": -2025.86
   },
   "2023-06": {
    "trades": 8,
    "sum_r_net": 8.975,
    "net_inr": 8762.79
   },
   "2023-07": {
    "trades": 10,
    "sum_r_net": 3.332,
    "net_inr": 3189.57
   },
   "2023-08": {
    "trades": 12,
    "sum_r_net": 7.044,
    "net_inr": 6695.51
   },
   "2023-09": {
    "trades": 8,
    "sum_r_net": -1.287,
    "net_inr": -1297.98
   },
   "2023-10": {
    "trades": 9,
    "sum_r_net": 5.973,
    "net_inr": 5912.56
   },
   "2023-11": {
    "trades": 9,
    "sum_r_net": 0.844,
    "net_inr": 843.93
   },
   "2023-12": {
    "trades": 10,
    "sum_r_net": 10.235,
    "net_inr": 9773.62
   },
   "2024-01": {
    "trades": 12,
    "sum_r_net": 2.961,
    "net_inr": 3070.16
   },
   "2024-02": {
    "trades": 13,
    "sum_r_net": -0.504,
    "net_inr": -601.78
   },
   "2024-03": {
    "trades": 14,
    "sum_r_net": -10.161,
    "net_inr": -9919.53
   },
   "2024-04": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2024-05": {
    "trades": 11,
    "sum_r_net": 1.142,
    "net_inr": 1092.12
   },
   "2024-06": {
    "trades": 14,
    "sum_r_net": 4.132,
    "net_inr": 4724.0
   },
   "2024-07": {
    "trades": 7,
    "sum_r_net": -3.722,
    "net_inr": -3371.06
   },
   "2024-08": {
    "trades": 10,
    "sum_r_net": -0.057,
    "net_inr": -20.2
   },
   "2024-09": {
    "trades": 8,
    "sum_r_net": -0.637,
    "net_inr": -503.68
   },
   "2024-10": {
    "trades": 11,
    "sum_r_net": 4.932,
    "net_inr": 4811.88
   },
   "2024-11": {
    "trades": 7,
    "sum_r_net": -2.076,
    "net_inr": -2179.58
   },
   "2024-12": {
    "trades": 8,
    "sum_r_net": -0.479,
    "net_inr": -410.43
   },
   "2025-01": {
    "trades": 9,
    "sum_r_net": 7.316,
    "net_inr": 6084.4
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
    "trades": 2,
    "sum_r_net": -2.087,
    "net_inr": -2018.52
   },
   "2025-06": {
    "trades": 7,
    "sum_r_net": 4.405,
    "net_inr": 4145.16
   },
   "2025-07": {
    "trades": 12,
    "sum_r_net": -6.571,
    "net_inr": -5664.69
   },
   "2025-08": {
    "trades": 4,
    "sum_r_net": -3.411,
    "net_inr": -2871.99
   },
   "2025-09": {
    "trades": 7,
    "sum_r_net": 1.518,
    "net_inr": 1477.46
   },
   "2025-10": {
    "trades": 8,
    "sum_r_net": 3.827,
    "net_inr": 3821.98
   }
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
