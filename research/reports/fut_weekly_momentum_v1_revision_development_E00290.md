# fut_weekly_momentum@1: revision_development stage

Experiment E00290, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 554 | yes |
| average net R | > 0.0 | 0.007 | yes |
| profit factor (net) | >= 1.1 | 1.033 | **no** |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 554,
 "win_rate": 0.4892,
 "avg_r": 0.0162,
 "avg_r_net": 0.007,
 "sum_r_net": 3.88,
 "profit_factor": 1.033,
 "max_drawdown_r": 19.49,
 "net_inr": -63887.06,
 "costs_inr": 134878.04,
 "avg_hold_days": 6.8,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 52,
   "avg_r_net": 0.0513
  },
  "2021": {
   "trades": 104,
   "avg_r_net": 0.0974
  },
  "2022": {
   "trades": 104,
   "avg_r_net": -0.0235
  },
  "2023": {
   "trades": 104,
   "avg_r_net": 0.0214
  },
  "2024": {
   "trades": 106,
   "avg_r_net": -0.0825
  },
  "2025": {
   "trades": 84,
   "avg_r_net": 0.0005
  }
 },
 "performance": {
  "trades": 554,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.107,
  "sortino": 0.172,
  "recovery_factor": 0.199,
  "worst_trade_r": -1.5266,
  "tail_loss_5pct_r": -1.0485,
  "worst_month_r": -2.825,
  "round_trips_per_year": 103.8,
  "turnover_inr_per_year": 179993125.0,
  "cost_to_gross_profit": 0.0412,
  "cost_to_total_gross": 1.8999,
  "exposure": 0.9826,
  "avg_open_positions": 2.215,
  "max_consecutive_losses": 10,
  "positive_months": 0.5156,
  "monthly": {
   "2020-07": {
    "trades": 6,
    "sum_r_net": 0.436,
    "net_inr": 8699.33
   },
   "2020-08": {
    "trades": 8,
    "sum_r_net": -0.754,
    "net_inr": -40408.31
   },
   "2020-09": {
    "trades": 10,
    "sum_r_net": -1.74,
    "net_inr": -61968.54
   },
   "2020-10": {
    "trades": 8,
    "sum_r_net": -2.475,
    "net_inr": -71812.15
   },
   "2020-11": {
    "trades": 8,
    "sum_r_net": 4.637,
    "net_inr": 144286.88
   },
   "2020-12": {
    "trades": 10,
    "sum_r_net": 2.422,
    "net_inr": 61850.34
   },
   "2021-01": {
    "trades": 9,
    "sum_r_net": -0.747,
    "net_inr": -16512.92
   },
   "2021-02": {
    "trades": 7,
    "sum_r_net": 2.659,
    "net_inr": 76357.78
   },
   "2021-03": {
    "trades": 8,
    "sum_r_net": 1.304,
    "net_inr": 46169.06
   },
   "2021-04": {
    "trades": 10,
    "sum_r_net": 0.901,
    "net_inr": 31958.09
   },
   "2021-05": {
    "trades": 8,
    "sum_r_net": 1.111,
    "net_inr": 38172.78
   },
   "2021-06": {
    "trades": 10,
    "sum_r_net": 0.631,
    "net_inr": 12115.12
   },
   "2021-07": {
    "trades": 8,
    "sum_r_net": -0.332,
    "net_inr": -9336.12
   },
   "2021-08": {
    "trades": 10,
    "sum_r_net": 1.001,
    "net_inr": 12285.42
   },
   "2021-09": {
    "trades": 8,
    "sum_r_net": 3.12,
    "net_inr": 51161.32
   },
   "2021-10": {
    "trades": 9,
    "sum_r_net": 0.336,
    "net_inr": 9042.72
   },
   "2021-11": {
    "trades": 9,
    "sum_r_net": 0.053,
    "net_inr": -6335.52
   },
   "2021-12": {
    "trades": 8,
    "sum_r_net": 0.148,
    "net_inr": 4217.24
   },
   "2022-01": {
    "trades": 8,
    "sum_r_net": -0.308,
    "net_inr": -5804.63
   },
   "2022-02": {
    "trades": 8,
    "sum_r_net": 0.919,
    "net_inr": 15137.57
   },
   "2022-03": {
    "trades": 10,
    "sum_r_net": 0.159,
    "net_inr": -3564.18
   },
   "2022-04": {
    "trades": 8,
    "sum_r_net": -2.437,
    "net_inr": -79745.19
   },
   "2022-05": {
    "trades": 10,
    "sum_r_net": 1.135,
    "net_inr": 26331.01
   },
   "2022-06": {
    "trades": 8,
    "sum_r_net": -2.238,
    "net_inr": -62927.13
   },
   "2022-07": {
    "trades": 8,
    "sum_r_net": -0.117,
    "net_inr": -9187.18
   },
   "2022-08": {
    "trades": 10,
    "sum_r_net": 2.058,
    "net_inr": 43669.97
   },
   "2022-09": {
    "trades": 8,
    "sum_r_net": 1.71,
    "net_inr": 33188.02
   },
   "2022-10": {
    "trades": 8,
    "sum_r_net": -1.929,
    "net_inr": -53341.82
   },
   "2022-11": {
    "trades": 10,
    "sum_r_net": 1.938,
    "net_inr": 36328.82
   },
   "2022-12": {
    "trades": 8,
    "sum_r_net": -2.825,
    "net_inr": -37320.05
   },
   "2023-01": {
    "trades": 10,
    "sum_r_net": -2.185,
    "net_inr": -40364.84
   },
   "2023-02": {
    "trades": 8,
    "sum_r_net": 0.618,
    "net_inr": 13026.39
   },
   "2023-03": {
    "trades": 8,
    "sum_r_net": 1.417,
    "net_inr": 20831.88
   },
   "2023-04": {
    "trades": 8,
    "sum_r_net": -2.537,
    "net_inr": -54514.87
   },
   "2023-05": {
    "trades": 10,
    "sum_r_net": 2.508,
    "net_inr": 34723.25
   },
   "2023-06": {
    "trades": 9,
    "sum_r_net": -1.515,
    "net_inr": -20011.98
   },
   "2023-07": {
    "trades": 7,
    "sum_r_net": 2.529,
    "net_inr": 27331.23
   },
   "2023-08": {
    "trades": 10,
    "sum_r_net": -2.61,
    "net_inr": -32608.41
   },
   "2023-09": {
    "trades": 8,
    "sum_r_net": -2.301,
    "net_inr": -32623.41
   },
   "2023-10": {
    "trades": 10,
    "sum_r_net": 1.115,
    "net_inr": 18662.59
   },
   "2023-11": {
    "trades": 8,
    "sum_r_net": -1.146,
    "net_inr": -17639.37
   },
   "2023-12": {
    "trades": 8,
    "sum_r_net": 5.678,
    "net_inr": 71405.11
   },
   "2024-01": {
    "trades": 10,
    "sum_r_net": 0.258,
    "net_inr": 8196.19
   },
   "2024-02": {
    "trades": 8,
    "sum_r_net": -0.949,
    "net_inr": -23607.08
   },
   "2024-03": {
    "trades": 8,
    "sum_r_net": -0.605,
    "net_inr": -7602.01
   },
   "2024-04": {
    "trades": 10,
    "sum_r_net": -1.221,
    "net_inr": -17131.02
   },
   "2024-05": {
    "trades": 8,
    "sum_r_net": -0.695,
    "net_inr": -15116.19
   },
   "2024-06": {
    "trades": 8,
    "sum_r_net": -0.703,
    "net_inr": -3230.05
   },
   "2024-07": {
    "trades": 10,
    "sum_r_net": 0.128,
    "net_inr": -3567.24
   },
   "2024-08": {
    "trades": 8,
    "sum_r_net": -1.853,
    "net_inr": -35811.61
   },
   "2024-09": {
    "trades": 8,
    "sum_r_net": 3.436,
    "net_inr": 61898.93
   },
   "2024-10": {
    "trades": 10,
    "sum_r_net": -2.498,
    "net_inr": -52337.48
   },
   "2024-11": {
    "trades": 8,
    "sum_r_net": -1.67,
    "net_inr": -55588.18
   },
   "2024-12": {
    "trades": 10,
    "sum_r_net": -2.418,
    "net_inr": -65339.87
   },
   "2025-01": {
    "trades": 8,
    "sum_r_net": 1.947,
    "net_inr": 53782.45
   },
   "2025-02": {
    "trades": 8,
    "sum_r_net": -1.13,
    "net_inr": -74614.65
   },
   "2025-03": {
    "trades": 8,
    "sum_r_net": -2.66,
    "net_inr": -135976.66
   },
   "2025-04": {
    "trades": 10,
    "sum_r_net": -1.962,
    "net_inr": -68028.5
   },
   "2025-05": {
    "trades": 8,
    "sum_r_net": 0.282,
    "net_inr": 23463.99
   },
   "2025-06": {
    "trades": 8,
    "sum_r_net": -0.978,
    "net_inr": -46398.01
   },
   "2025-07": {
    "trades": 10,
    "sum_r_net": -0.108,
    "net_inr": -4484.02
   },
   "2025-08": {
    "trades": 8,
    "sum_r_net": 0.218,
    "net_inr": 11070.47
   },
   "2025-09": {
    "trades": 10,
    "sum_r_net": 0.165,
    "net_inr": 14826.94
   },
   "2025-10": {
    "trades": 8,
    "sum_r_net": 4.552,
    "net_inr": 190781.24
   }
  }
 },
 "fill_audit": {
  "clean": true,
  "checked": 554,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 554,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "fut_weekly_momentum@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 127,
  "values_compared": 116654,
  "engine_trades_compared": 5700
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
