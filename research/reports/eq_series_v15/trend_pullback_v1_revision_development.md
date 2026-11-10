# trend_pullback@1: revision_development stage

Experiment E00257, 2026-11-11. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 311 | yes |
| average net R | > 0.0 | 0.1395 | yes |
| profit factor (net) | >= 1.1 | 1.449 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 311,
 "win_rate": 0.5273,
 "avg_r": 0.1952,
 "avg_r_net": 0.1395,
 "sum_r_net": 43.39,
 "profit_factor": 1.449,
 "max_drawdown_r": 17.29,
 "net_inr": 43062.28,
 "costs_inr": 15218.75,
 "avg_hold_days": 11.8,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 25,
   "avg_r_net": 0.43
  },
  "2021": {
   "trades": 81,
   "avg_r_net": 0.0398
  },
  "2022": {
   "trades": 39,
   "avg_r_net": -0.1556
  },
  "2023": {
   "trades": 54,
   "avg_r_net": 0.1821
  },
  "2024": {
   "trades": 83,
   "avg_r_net": 0.2149
  },
  "2025": {
   "trades": 29,
   "avg_r_net": 0.2695
  }
 },
 "performance": {
  "trades": 311,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.77,
  "sortino": 1.777,
  "recovery_factor": 2.509,
  "worst_trade_r": -1.9013,
  "tail_loss_5pct_r": -1.1591,
  "worst_month_r": -5.413,
  "round_trips_per_year": 58.3,
  "turnover_inr_per_year": 1794208.0,
  "cost_to_gross_profit": 0.107,
  "cost_to_total_gross": 0.2611,
  "exposure": 0.5762,
  "avg_open_positions": 2.043,
  "max_consecutive_losses": 9,
  "positive_months": 0.4219,
  "monthly": {
   "2020-07": {
    "trades": 1,
    "sum_r_net": -1.037,
    "net_inr": -884.93
   },
   "2020-08": {
    "trades": 3,
    "sum_r_net": 2.885,
    "net_inr": 2842.9
   },
   "2020-09": {
    "trades": 6,
    "sum_r_net": 1.265,
    "net_inr": 1242.37
   },
   "2020-10": {
    "trades": 4,
    "sum_r_net": -0.15,
    "net_inr": -159.59
   },
   "2020-11": {
    "trades": 1,
    "sum_r_net": 0.522,
    "net_inr": 510.87
   },
   "2020-12": {
    "trades": 1,
    "sum_r_net": -1.062,
    "net_inr": -1062.17
   },
   "2021-01": {
    "trades": 11,
    "sum_r_net": 6.11,
    "net_inr": 6009.68
   },
   "2021-02": {
    "trades": 23,
    "sum_r_net": 7.626,
    "net_inr": 7220.43
   },
   "2021-03": {
    "trades": 3,
    "sum_r_net": -2.605,
    "net_inr": -2241.27
   },
   "2021-04": {
    "trades": 6,
    "sum_r_net": 0.046,
    "net_inr": -540.9
   },
   "2021-05": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2021-06": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2021-07": {
    "trades": 6,
    "sum_r_net": 2.215,
    "net_inr": 2222.17
   },
   "2021-08": {
    "trades": 12,
    "sum_r_net": -0.001,
    "net_inr": -24.33
   },
   "2021-09": {
    "trades": 5,
    "sum_r_net": 1.845,
    "net_inr": 1839.41
   },
   "2021-10": {
    "trades": 8,
    "sum_r_net": -3.723,
    "net_inr": -3489.61
   },
   "2021-11": {
    "trades": 15,
    "sum_r_net": -1.897,
    "net_inr": -1995.26
   },
   "2021-12": {
    "trades": 1,
    "sum_r_net": 1.937,
    "net_inr": 1820.1
   },
   "2022-01": {
    "trades": 1,
    "sum_r_net": 0.58,
    "net_inr": 549.31
   },
   "2022-02": {
    "trades": 8,
    "sum_r_net": -5.413,
    "net_inr": -5231.84
   },
   "2022-03": {
    "trades": 2,
    "sum_r_net": 0.272,
    "net_inr": 287.63
   },
   "2022-04": {
    "trades": 1,
    "sum_r_net": -1.045,
    "net_inr": -1036.02
   },
   "2022-05": {
    "trades": 2,
    "sum_r_net": -2.095,
    "net_inr": -2018.57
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
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-09": {
    "trades": 1,
    "sum_r_net": -1.062,
    "net_inr": -1059.16
   },
   "2022-10": {
    "trades": 6,
    "sum_r_net": 5.071,
    "net_inr": 5022.94
   },
   "2022-11": {
    "trades": 2,
    "sum_r_net": -1.499,
    "net_inr": -1470.24
   },
   "2022-12": {
    "trades": 5,
    "sum_r_net": -4.733,
    "net_inr": -2837.0
   },
   "2023-01": {
    "trades": 13,
    "sum_r_net": 3.532,
    "net_inr": 3528.2
   },
   "2023-02": {
    "trades": 2,
    "sum_r_net": -0.301,
    "net_inr": -303.87
   },
   "2023-03": {
    "trades": 3,
    "sum_r_net": -2.599,
    "net_inr": -2571.72
   },
   "2023-04": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-05": {
    "trades": 1,
    "sum_r_net": -0.027,
    "net_inr": -27.21
   },
   "2023-06": {
    "trades": 2,
    "sum_r_net": -0.497,
    "net_inr": -533.67
   },
   "2023-07": {
    "trades": 3,
    "sum_r_net": -1.299,
    "net_inr": -1222.27
   },
   "2023-08": {
    "trades": 12,
    "sum_r_net": 4.526,
    "net_inr": 4539.55
   },
   "2023-09": {
    "trades": 2,
    "sum_r_net": 1.623,
    "net_inr": 1624.29
   },
   "2023-10": {
    "trades": 7,
    "sum_r_net": -0.705,
    "net_inr": -563.95
   },
   "2023-11": {
    "trades": 17,
    "sum_r_net": 7.938,
    "net_inr": 7747.11
   },
   "2023-12": {
    "trades": 1,
    "sum_r_net": 0.541,
    "net_inr": 521.17
   },
   "2024-01": {
    "trades": 3,
    "sum_r_net": -0.119,
    "net_inr": -133.87
   },
   "2024-02": {
    "trades": 8,
    "sum_r_net": 6.416,
    "net_inr": 6032.27
   },
   "2024-03": {
    "trades": 5,
    "sum_r_net": -3.416,
    "net_inr": -3499.5
   },
   "2024-04": {
    "trades": 17,
    "sum_r_net": 12.655,
    "net_inr": 12452.4
   },
   "2024-05": {
    "trades": 8,
    "sum_r_net": -0.659,
    "net_inr": -635.69
   },
   "2024-06": {
    "trades": 10,
    "sum_r_net": 2.282,
    "net_inr": 1742.17
   },
   "2024-07": {
    "trades": 3,
    "sum_r_net": -0.187,
    "net_inr": 85.08
   },
   "2024-08": {
    "trades": 12,
    "sum_r_net": 1.418,
    "net_inr": 1188.68
   },
   "2024-09": {
    "trades": 2,
    "sum_r_net": 0.483,
    "net_inr": 482.35
   },
   "2024-10": {
    "trades": 12,
    "sum_r_net": 0.041,
    "net_inr": -158.78
   },
   "2024-11": {
    "trades": 4,
    "sum_r_net": -0.839,
    "net_inr": -769.8
   },
   "2024-12": {
    "trades": 1,
    "sum_r_net": 0.716,
    "net_inr": 704.16
   },
   "2025-01": {
    "trades": 1,
    "sum_r_net": -1.05,
    "net_inr": -1007.39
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
    "sum_r_net": -0.677,
    "net_inr": -678.25
   },
   "2025-06": {
    "trades": 1,
    "sum_r_net": -0.728,
    "net_inr": -685.33
   },
   "2025-07": {
    "trades": 6,
    "sum_r_net": 4.328,
    "net_inr": 4185.26
   },
   "2025-08": {
    "trades": 9,
    "sum_r_net": 1.119,
    "net_inr": 839.29
   },
   "2025-09": {
    "trades": 3,
    "sum_r_net": -0.756,
    "net_inr": -782.22
   },
   "2025-10": {
    "trades": 7,
    "sum_r_net": 5.58,
    "net_inr": 5446.9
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
  "checked": 311,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 311,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "trend_pullback@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 364,
  "values_compared": 2929933,
  "engine_trades_compared": 3392
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
