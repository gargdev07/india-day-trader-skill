# high52_trend@1: revision_development stage

Experiment E00241, 2026-11-11. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 2891 | yes |
| average net R | > 0.0 | 0.1094 | yes |
| profit factor (net) | >= 1.1 | 1.299 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 2891,
 "win_rate": 0.3584,
 "avg_r": 0.1669,
 "avg_r_net": 0.1094,
 "sum_r_net": 316.35,
 "profit_factor": 1.299,
 "max_drawdown_r": 133.42,
 "net_inr": 341809.09,
 "costs_inr": 122202.02,
 "avg_hold_days": 22.0,
 "data_ended": 1,
 "by_year": {
  "2020": {
   "trades": 285,
   "avg_r_net": 0.3818
  },
  "2021": {
   "trades": 731,
   "avg_r_net": 0.1589
  },
  "2022": {
   "trades": 254,
   "avg_r_net": -0.1842
  },
  "2023": {
   "trades": 671,
   "avg_r_net": 0.3536
  },
  "2024": {
   "trades": 762,
   "avg_r_net": -0.0876
  },
  "2025": {
   "trades": 188,
   "avg_r_net": -0.1721
  }
 },
 "performance": {
  "trades": 2891,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.877,
  "sortino": 2.36,
  "recovery_factor": 2.371,
  "worst_trade_r": -3.7247,
  "tail_loss_5pct_r": -1.2678,
  "worst_month_r": -27.019,
  "round_trips_per_year": 541.8,
  "turnover_inr_per_year": 13318105.0,
  "cost_to_gross_profit": 0.0912,
  "cost_to_total_gross": 0.2634,
  "exposure": 0.8871,
  "avg_open_positions": 34.121,
  "max_consecutive_losses": 29,
  "positive_months": 0.4531,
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
    "trades": 59,
    "sum_r_net": 25.115,
    "net_inr": 24420.41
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
    "trades": 60,
    "sum_r_net": 2.494,
    "net_inr": 2775.48
   },
   "2021-01": {
    "trades": 98,
    "sum_r_net": 26.754,
    "net_inr": 24930.37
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
    "trades": 68,
    "sum_r_net": 17.019,
    "net_inr": 16081.32
   },
   "2021-07": {
    "trades": 68,
    "sum_r_net": 20.37,
    "net_inr": 19502.41
   },
   "2021-08": {
    "trades": 70,
    "sum_r_net": 12.643,
    "net_inr": 11186.6
   },
   "2021-09": {
    "trades": 79,
    "sum_r_net": 28.307,
    "net_inr": 26114.74
   },
   "2021-10": {
    "trades": 93,
    "sum_r_net": 15.157,
    "net_inr": 15003.55
   },
   "2021-11": {
    "trades": 61,
    "sum_r_net": -5.219,
    "net_inr": -3324.7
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
    "trades": 21,
    "sum_r_net": -7.836,
    "net_inr": -7645.84
   },
   "2022-03": {
    "trades": 2,
    "sum_r_net": -1.879,
    "net_inr": -1619.31
   },
   "2022-04": {
    "trades": 36,
    "sum_r_net": -11.839,
    "net_inr": -11322.96
   },
   "2022-05": {
    "trades": 13,
    "sum_r_net": 9.261,
    "net_inr": 7994.22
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
    "trades": 55,
    "sum_r_net": 9.296,
    "net_inr": 9029.24
   },
   "2022-10": {
    "trades": 14,
    "sum_r_net": -3.11,
    "net_inr": -41.9
   },
   "2022-11": {
    "trades": 35,
    "sum_r_net": -12.124,
    "net_inr": -10966.38
   },
   "2022-12": {
    "trades": 38,
    "sum_r_net": -6.15,
    "net_inr": -5861.01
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
    "trades": 94,
    "sum_r_net": 20.762,
    "net_inr": 20195.68
   },
   "2023-10": {
    "trades": 73,
    "sum_r_net": -16.924,
    "net_inr": -15664.92
   },
   "2023-11": {
    "trades": 30,
    "sum_r_net": 7.202,
    "net_inr": 7228.12
   },
   "2023-12": {
    "trades": 79,
    "sum_r_net": 16.899,
    "net_inr": 16304.68
   },
   "2024-01": {
    "trades": 123,
    "sum_r_net": 91.581,
    "net_inr": 89409.88
   },
   "2024-02": {
    "trades": 118,
    "sum_r_net": 69.666,
    "net_inr": 67095.27
   },
   "2024-03": {
    "trades": 72,
    "sum_r_net": 13.776,
    "net_inr": 13606.71
   },
   "2024-04": {
    "trades": 35,
    "sum_r_net": -10.628,
    "net_inr": -10286.97
   },
   "2024-05": {
    "trades": 89,
    "sum_r_net": -3.66,
    "net_inr": -5151.2
   },
   "2024-06": {
    "trades": 80,
    "sum_r_net": -27.019,
    "net_inr": -27561.85
   },
   "2024-07": {
    "trades": 93,
    "sum_r_net": 4.588,
    "net_inr": 2959.44
   },
   "2024-08": {
    "trades": 60,
    "sum_r_net": -5.784,
    "net_inr": -4484.61
   },
   "2024-09": {
    "trades": 55,
    "sum_r_net": 16.582,
    "net_inr": 15680.09
   },
   "2024-10": {
    "trades": 80,
    "sum_r_net": -18.148,
    "net_inr": -14640.73
   },
   "2024-11": {
    "trades": 22,
    "sum_r_net": -14.779,
    "net_inr": -10126.85
   },
   "2024-12": {
    "trades": 33,
    "sum_r_net": -11.713,
    "net_inr": -8609.42
   },
   "2025-01": {
    "trades": 16,
    "sum_r_net": -3.486,
    "net_inr": -3138.27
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
    "trades": 22,
    "sum_r_net": -12.284,
    "net_inr": -9560.34
   },
   "2025-07": {
    "trades": 39,
    "sum_r_net": -8.447,
    "net_inr": -3094.35
   },
   "2025-08": {
    "trades": 23,
    "sum_r_net": -9.027,
    "net_inr": -2162.25
   },
   "2025-09": {
    "trades": 31,
    "sum_r_net": -5.086,
    "net_inr": 3510.5
   },
   "2025-10": {
    "trades": 37,
    "sum_r_net": 30.157,
    "net_inr": 16860.53
   }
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
  "checked": 2891,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 2891,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "high52_trend@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 2203,
  "values_compared": 6316130,
  "engine_trades_compared": 32186
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
