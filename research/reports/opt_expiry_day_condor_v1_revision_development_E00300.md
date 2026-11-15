# opt_expiry_day_condor@1: revision_development stage

Experiment E00300, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 476 | yes |
| average net R | > 0.0 | -0.0364 | **no** |
| profit factor (net) | >= 1.1 | 0.84 | **no** |
| fills realistic | every leg filled at its contract's price, by its rule | 0 | yes |
| costs reconcile | legs complete and closed, values, P&L, costs (reference) and max loss reconcile | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 476,
 "win_rate": 0.6681,
 "avg_r": 0.084,
 "avg_r_net": -0.0364,
 "sum_r_net": -17.34,
 "profit_factor": 0.84,
 "max_drawdown_r": 29.77,
 "net_inr": -46524.76,
 "costs_inr": 91721.0,
 "avg_hold_days": 0.0,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 52,
   "avg_r_net": -0.0801
  },
  "2021": {
   "trades": 93,
   "avg_r_net": 0.128
  },
  "2022": {
   "trades": 93,
   "avg_r_net": -0.0977
  },
  "2023": {
   "trades": 95,
   "avg_r_net": -0.107
  },
  "2024": {
   "trades": 93,
   "avg_r_net": -0.074
  },
  "2025": {
   "trades": 50,
   "avg_r_net": 0.0211
  }
 },
 "performance": {
  "trades": 476,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.403,
  "sortino": -0.54,
  "recovery_factor": -0.583,
  "worst_trade_r": -2.9511,
  "tail_loss_5pct_r": -1.3599,
  "worst_month_r": -5.249,
  "round_trips_per_year": 89.2,
  "turnover_inr_per_year": 379234.0,
  "cost_to_gross_profit": 0.3959,
  "cost_to_total_gross": 2.0294,
  "exposure": 0.1616,
  "avg_open_positions": 0.244,
  "max_consecutive_losses": 8,
  "positive_months": 0.5469,
  "monthly": {
   "2020-07": {
    "trades": 10,
    "sum_r_net": 0.766,
    "net_inr": 2162.2
   },
   "2020-08": {
    "trades": 6,
    "sum_r_net": 2.279,
    "net_inr": 4129.79
   },
   "2020-09": {
    "trades": 8,
    "sum_r_net": -3.596,
    "net_inr": -6639.89
   },
   "2020-10": {
    "trades": 10,
    "sum_r_net": -3.289,
    "net_inr": -6939.1
   },
   "2020-11": {
    "trades": 8,
    "sum_r_net": -1.605,
    "net_inr": -2502.58
   },
   "2020-12": {
    "trades": 10,
    "sum_r_net": 1.28,
    "net_inr": 1792.33
   },
   "2021-01": {
    "trades": 6,
    "sum_r_net": 1.589,
    "net_inr": 1291.71
   },
   "2021-02": {
    "trades": 8,
    "sum_r_net": 0.989,
    "net_inr": 1591.26
   },
   "2021-03": {
    "trades": 8,
    "sum_r_net": 2.3,
    "net_inr": 1682.39
   },
   "2021-04": {
    "trades": 6,
    "sum_r_net": 1.718,
    "net_inr": 4206.53
   },
   "2021-05": {
    "trades": 8,
    "sum_r_net": 2.16,
    "net_inr": 5767.93
   },
   "2021-06": {
    "trades": 7,
    "sum_r_net": 1.461,
    "net_inr": 2296.19
   },
   "2021-07": {
    "trades": 7,
    "sum_r_net": -1.398,
    "net_inr": -2575.55
   },
   "2021-08": {
    "trades": 7,
    "sum_r_net": 1.656,
    "net_inr": 1625.78
   },
   "2021-09": {
    "trades": 10,
    "sum_r_net": -4.308,
    "net_inr": -6381.4
   },
   "2021-10": {
    "trades": 8,
    "sum_r_net": -3.929,
    "net_inr": -7350.3
   },
   "2021-11": {
    "trades": 8,
    "sum_r_net": -0.541,
    "net_inr": -1189.51
   },
   "2021-12": {
    "trades": 10,
    "sum_r_net": 10.209,
    "net_inr": 3290.76
   },
   "2022-01": {
    "trades": 6,
    "sum_r_net": 0.439,
    "net_inr": 619.1
   },
   "2022-02": {
    "trades": 7,
    "sum_r_net": -3.26,
    "net_inr": -2344.83
   },
   "2022-03": {
    "trades": 9,
    "sum_r_net": 1.251,
    "net_inr": 3260.29
   },
   "2022-04": {
    "trades": 8,
    "sum_r_net": -0.925,
    "net_inr": -1391.74
   },
   "2022-05": {
    "trades": 8,
    "sum_r_net": -4.979,
    "net_inr": -10640.1
   },
   "2022-06": {
    "trades": 10,
    "sum_r_net": 0.644,
    "net_inr": -656.54
   },
   "2022-07": {
    "trades": 8,
    "sum_r_net": -2.025,
    "net_inr": -4353.57
   },
   "2022-08": {
    "trades": 8,
    "sum_r_net": 0.204,
    "net_inr": 345.85
   },
   "2022-09": {
    "trades": 8,
    "sum_r_net": 0.445,
    "net_inr": 457.46
   },
   "2022-10": {
    "trades": 4,
    "sum_r_net": 1.268,
    "net_inr": 2485.5
   },
   "2022-11": {
    "trades": 7,
    "sum_r_net": 0.259,
    "net_inr": 1304.87
   },
   "2022-12": {
    "trades": 10,
    "sum_r_net": -2.408,
    "net_inr": -1966.17
   },
   "2023-01": {
    "trades": 8,
    "sum_r_net": -2.019,
    "net_inr": -2244.35
   },
   "2023-02": {
    "trades": 8,
    "sum_r_net": 1.62,
    "net_inr": 3418.59
   },
   "2023-03": {
    "trades": 9,
    "sum_r_net": 0.308,
    "net_inr": 559.65
   },
   "2023-04": {
    "trades": 8,
    "sum_r_net": 0.423,
    "net_inr": 468.12
   },
   "2023-05": {
    "trades": 7,
    "sum_r_net": -0.326,
    "net_inr": -750.98
   },
   "2023-06": {
    "trades": 7,
    "sum_r_net": -1.822,
    "net_inr": -2923.05
   },
   "2023-07": {
    "trades": 8,
    "sum_r_net": 0.353,
    "net_inr": -473.94
   },
   "2023-08": {
    "trades": 10,
    "sum_r_net": -1.094,
    "net_inr": -2069.59
   },
   "2023-09": {
    "trades": 6,
    "sum_r_net": -2.995,
    "net_inr": -2763.53
   },
   "2023-10": {
    "trades": 8,
    "sum_r_net": -3.95,
    "net_inr": -4076.21
   },
   "2023-11": {
    "trades": 9,
    "sum_r_net": -0.03,
    "net_inr": -194.9
   },
   "2023-12": {
    "trades": 7,
    "sum_r_net": -0.637,
    "net_inr": -77.43
   },
   "2024-01": {
    "trades": 9,
    "sum_r_net": -1.232,
    "net_inr": -4004.15
   },
   "2024-02": {
    "trades": 9,
    "sum_r_net": 0.152,
    "net_inr": 515.87
   },
   "2024-03": {
    "trades": 8,
    "sum_r_net": 1.864,
    "net_inr": 2823.66
   },
   "2024-04": {
    "trades": 8,
    "sum_r_net": 1.188,
    "net_inr": 1752.85
   },
   "2024-05": {
    "trades": 8,
    "sum_r_net": -5.249,
    "net_inr": -5166.59
   },
   "2024-06": {
    "trades": 8,
    "sum_r_net": -1.531,
    "net_inr": -6340.0
   },
   "2024-07": {
    "trades": 8,
    "sum_r_net": 0.803,
    "net_inr": 2655.77
   },
   "2024-08": {
    "trades": 9,
    "sum_r_net": 1.833,
    "net_inr": 3754.79
   },
   "2024-09": {
    "trades": 8,
    "sum_r_net": -1.842,
    "net_inr": -3383.81
   },
   "2024-10": {
    "trades": 9,
    "sum_r_net": 0.221,
    "net_inr": 281.79
   },
   "2024-11": {
    "trades": 6,
    "sum_r_net": -2.985,
    "net_inr": -4215.35
   },
   "2024-12": {
    "trades": 3,
    "sum_r_net": -0.107,
    "net_inr": -153.09
   },
   "2025-01": {
    "trades": 6,
    "sum_r_net": -0.669,
    "net_inr": -9908.59
   },
   "2025-02": {
    "trades": 3,
    "sum_r_net": 0.729,
    "net_inr": 4110.98
   },
   "2025-03": {
    "trades": 5,
    "sum_r_net": 0.479,
    "net_inr": 309.51
   },
   "2025-04": {
    "trades": 6,
    "sum_r_net": 0.014,
    "net_inr": -1003.39
   },
   "2025-05": {
    "trades": 5,
    "sum_r_net": -0.341,
    "net_inr": -1626.01
   },
   "2025-06": {
    "trades": 5,
    "sum_r_net": -2.53,
    "net_inr": -11299.04
   },
   "2025-07": {
    "trades": 6,
    "sum_r_net": 0.4,
    "net_inr": 1322.39
   },
   "2025-08": {
    "trades": 3,
    "sum_r_net": 1.075,
    "net_inr": 4476.95
   },
   "2025-09": {
    "trades": 6,
    "sum_r_net": 0.83,
    "net_inr": 2512.58
   },
   "2025-10": {
    "trades": 5,
    "sum_r_net": 1.064,
    "net_inr": 3807.08
   }
  }
 },
 "unfilled_attempts": 5,
 "stale_legs": 0,
 "fill_audit": {
  "clean": true,
  "checked": 476,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 476,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "options_liquidity": {
  "orders": 1904,
  "flags": {},
  "shown": [],
  "spreads": "not measurable: no bid/ask history",
  "depth": "not measurable: no order-book history",
  "measured_on": "the session before each order"
 },
 "look_ahead_audit": {
  "strategy": "opt_expiry_day_condor@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 39,
  "values_compared": 39,
  "engine_trades_compared": 5190
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
