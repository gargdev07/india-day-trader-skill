# sector_momentum@1: revision_development stage

Experiment E00321, 2026-11-16. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 268 | yes |
| average net R | > 0.0 | 0.1002 | yes |
| profit factor (net) | >= 1.1 | 1.257 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 268,
 "win_rate": 0.4664,
 "avg_r": 0.1357,
 "avg_r_net": 0.1002,
 "sum_r_net": 26.86,
 "profit_factor": 1.257,
 "max_drawdown_r": 16.72,
 "net_inr": 25482.67,
 "costs_inr": 8945.52,
 "avg_hold_days": 24.9,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 25,
   "avg_r_net": 0.383
  },
  "2021": {
   "trades": 62,
   "avg_r_net": 0.2634
  },
  "2022": {
   "trades": 40,
   "avg_r_net": 0.1095
  },
  "2023": {
   "trades": 60,
   "avg_r_net": 0.133
  },
  "2024": {
   "trades": 61,
   "avg_r_net": -0.0963
  },
  "2025": {
   "trades": 20,
   "avg_r_net": -0.2761
  }
 },
 "performance": {
  "trades": 268,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.496,
  "sortino": 1.009,
  "recovery_factor": 1.607,
  "worst_trade_r": -1.1998,
  "tail_loss_5pct_r": -1.0651,
  "worst_month_r": -5.176,
  "round_trips_per_year": 50.2,
  "turnover_inr_per_year": 823941.0,
  "cost_to_gross_profit": 0.0696,
  "cost_to_total_gross": 0.2598,
  "exposure": 0.8014,
  "avg_open_positions": 3.567,
  "max_consecutive_losses": 11,
  "positive_months": 0.4219,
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
    "trades": 5,
    "sum_r_net": 1.477,
    "net_inr": 1496.19
   },
   "2020-10": {
    "trades": 4,
    "sum_r_net": -2.533,
    "net_inr": -2497.47
   },
   "2020-11": {
    "trades": 4,
    "sum_r_net": 0.321,
    "net_inr": 355.13
   },
   "2020-12": {
    "trades": 8,
    "sum_r_net": 9.056,
    "net_inr": 9056.5
   },
   "2021-01": {
    "trades": 6,
    "sum_r_net": -0.81,
    "net_inr": -832.36
   },
   "2021-02": {
    "trades": 4,
    "sum_r_net": -0.501,
    "net_inr": -500.49
   },
   "2021-03": {
    "trades": 6,
    "sum_r_net": 8.344,
    "net_inr": 8083.34
   },
   "2021-04": {
    "trades": 4,
    "sum_r_net": 0.484,
    "net_inr": 433.73
   },
   "2021-05": {
    "trades": 6,
    "sum_r_net": 4.877,
    "net_inr": 4852.88
   },
   "2021-06": {
    "trades": 6,
    "sum_r_net": -2.278,
    "net_inr": -2016.67
   },
   "2021-07": {
    "trades": 4,
    "sum_r_net": 4.698,
    "net_inr": 4660.46
   },
   "2021-08": {
    "trades": 8,
    "sum_r_net": 1.493,
    "net_inr": 1551.77
   },
   "2021-09": {
    "trades": 2,
    "sum_r_net": -0.741,
    "net_inr": -737.42
   },
   "2021-10": {
    "trades": 8,
    "sum_r_net": 4.727,
    "net_inr": 4141.33
   },
   "2021-11": {
    "trades": 4,
    "sum_r_net": 0.121,
    "net_inr": -31.82
   },
   "2021-12": {
    "trades": 7,
    "sum_r_net": -2.413,
    "net_inr": -2073.15
   },
   "2022-01": {
    "trades": 3,
    "sum_r_net": -2.493,
    "net_inr": -2441.99
   },
   "2022-02": {
    "trades": 7,
    "sum_r_net": -2.907,
    "net_inr": -2633.18
   },
   "2022-03": {
    "trades": 1,
    "sum_r_net": -0.43,
    "net_inr": -370.81
   },
   "2022-04": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-05": {
    "trades": 6,
    "sum_r_net": 6.971,
    "net_inr": 6591.67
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
    "trades": 11,
    "sum_r_net": 0.317,
    "net_inr": -104.53
   },
   "2022-10": {
    "trades": 1,
    "sum_r_net": -0.308,
    "net_inr": -307.82
   },
   "2022-11": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-12": {
    "trades": 10,
    "sum_r_net": 2.497,
    "net_inr": 2554.69
   },
   "2023-01": {
    "trades": 4,
    "sum_r_net": -1.743,
    "net_inr": -1708.87
   },
   "2023-02": {
    "trades": 7,
    "sum_r_net": -2.882,
    "net_inr": -2827.61
   },
   "2023-03": {
    "trades": 5,
    "sum_r_net": -3.762,
    "net_inr": -3640.05
   },
   "2023-04": {
    "trades": 3,
    "sum_r_net": -0.313,
    "net_inr": -350.19
   },
   "2023-05": {
    "trades": 3,
    "sum_r_net": -3.147,
    "net_inr": -3023.87
   },
   "2023-06": {
    "trades": 3,
    "sum_r_net": 7.199,
    "net_inr": 6983.55
   },
   "2023-07": {
    "trades": 5,
    "sum_r_net": -0.334,
    "net_inr": -302.67
   },
   "2023-08": {
    "trades": 8,
    "sum_r_net": 5.788,
    "net_inr": 5857.42
   },
   "2023-09": {
    "trades": 5,
    "sum_r_net": -0.629,
    "net_inr": -638.05
   },
   "2023-10": {
    "trades": 7,
    "sum_r_net": 0.969,
    "net_inr": 1000.52
   },
   "2023-11": {
    "trades": 3,
    "sum_r_net": 0.018,
    "net_inr": 34.26
   },
   "2023-12": {
    "trades": 4,
    "sum_r_net": 2.725,
    "net_inr": 2647.78
   },
   "2024-01": {
    "trades": 5,
    "sum_r_net": 4.405,
    "net_inr": 4309.65
   },
   "2024-02": {
    "trades": 8,
    "sum_r_net": 0.916,
    "net_inr": 818.72
   },
   "2024-03": {
    "trades": 9,
    "sum_r_net": -5.176,
    "net_inr": -5095.05
   },
   "2024-04": {
    "trades": 1,
    "sum_r_net": 0.033,
    "net_inr": 32.88
   },
   "2024-05": {
    "trades": 4,
    "sum_r_net": 0.114,
    "net_inr": 96.05
   },
   "2024-06": {
    "trades": 8,
    "sum_r_net": 4.591,
    "net_inr": 2941.26
   },
   "2024-07": {
    "trades": 4,
    "sum_r_net": -0.623,
    "net_inr": -642.83
   },
   "2024-08": {
    "trades": 7,
    "sum_r_net": 0.124,
    "net_inr": 118.83
   },
   "2024-09": {
    "trades": 4,
    "sum_r_net": -0.832,
    "net_inr": -784.54
   },
   "2024-10": {
    "trades": 8,
    "sum_r_net": -4.083,
    "net_inr": -3604.06
   },
   "2024-11": {
    "trades": 2,
    "sum_r_net": -1.11,
    "net_inr": -1092.69
   },
   "2024-12": {
    "trades": 4,
    "sum_r_net": -1.722,
    "net_inr": -1794.08
   },
   "2025-01": {
    "trades": 2,
    "sum_r_net": 1.892,
    "net_inr": 1584.76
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
    "trades": 4,
    "sum_r_net": 0.307,
    "net_inr": 275.84
   },
   "2025-07": {
    "trades": 7,
    "sum_r_net": -2.589,
    "net_inr": -2227.02
   },
   "2025-08": {
    "trades": 1,
    "sum_r_net": -0.692,
    "net_inr": -400.31
   },
   "2025-09": {
    "trades": 4,
    "sum_r_net": -1.691,
    "net_inr": -1511.79
   },
   "2025-10": {
    "trades": 2,
    "sum_r_net": 1.228,
    "net_inr": 1213.37
   }
  }
 },
 "skipped_entries": {
  "total": 9,
  "by_reason": {
   "below 1 share by risk or capital": 9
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
  "checked": 268,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 268,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "sector_momentum@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 10,
  "values_compared": 2885941,
  "engine_trades_compared": 2960
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
