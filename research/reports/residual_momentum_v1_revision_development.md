# residual_momentum@1: revision_development stage

Experiment E00315, 2026-11-16. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 507 | yes |
| average net R | > 0.0 | 0.1223 | yes |
| profit factor (net) | >= 1.1 | 1.398 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 507,
 "win_rate": 0.5247,
 "avg_r": 0.1635,
 "avg_r_net": 0.1223,
 "sum_r_net": 62.0,
 "profit_factor": 1.398,
 "max_drawdown_r": 20.03,
 "net_inr": 59685.67,
 "costs_inr": 19657.28,
 "avg_hold_days": 26.1,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 49,
   "avg_r_net": 0.5727
  },
  "2021": {
   "trades": 119,
   "avg_r_net": 0.1254
  },
  "2022": {
   "trades": 69,
   "avg_r_net": -0.0653
  },
  "2023": {
   "trades": 107,
   "avg_r_net": 0.3102
  },
  "2024": {
   "trades": 116,
   "avg_r_net": -0.0991
  },
  "2025": {
   "trades": 47,
   "avg_r_net": 0.0388
  }
 },
 "performance": {
  "trades": 507,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.872,
  "sortino": 1.722,
  "recovery_factor": 3.096,
  "worst_trade_r": -2.2249,
  "tail_loss_5pct_r": -1.128,
  "worst_month_r": -7.796,
  "round_trips_per_year": 95.0,
  "turnover_inr_per_year": 2028914.0,
  "cost_to_gross_profit": 0.0902,
  "cost_to_total_gross": 0.2478,
  "exposure": 0.8014,
  "avg_open_positions": 7.06,
  "max_consecutive_losses": 16,
  "positive_months": 0.4531,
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
    "trades": 10,
    "sum_r_net": 6.133,
    "net_inr": 6019.8
   },
   "2020-10": {
    "trades": 10,
    "sum_r_net": 6.014,
    "net_inr": 5844.92
   },
   "2020-11": {
    "trades": 9,
    "sum_r_net": -3.513,
    "net_inr": -3419.42
   },
   "2020-12": {
    "trades": 11,
    "sum_r_net": 12.783,
    "net_inr": 11941.27
   },
   "2021-01": {
    "trades": 10,
    "sum_r_net": 5.607,
    "net_inr": 5390.85
   },
   "2021-02": {
    "trades": 8,
    "sum_r_net": -0.247,
    "net_inr": -346.48
   },
   "2021-03": {
    "trades": 12,
    "sum_r_net": 2.095,
    "net_inr": 2116.38
   },
   "2021-04": {
    "trades": 8,
    "sum_r_net": 2.982,
    "net_inr": 2931.04
   },
   "2021-05": {
    "trades": 11,
    "sum_r_net": -0.934,
    "net_inr": -1226.37
   },
   "2021-06": {
    "trades": 9,
    "sum_r_net": 3.91,
    "net_inr": 3636.39
   },
   "2021-07": {
    "trades": 10,
    "sum_r_net": 5.924,
    "net_inr": 5581.05
   },
   "2021-08": {
    "trades": 16,
    "sum_r_net": -6.578,
    "net_inr": -6405.69
   },
   "2021-09": {
    "trades": 4,
    "sum_r_net": 4.113,
    "net_inr": 3850.88
   },
   "2021-10": {
    "trades": 11,
    "sum_r_net": -0.895,
    "net_inr": -962.81
   },
   "2021-11": {
    "trades": 11,
    "sum_r_net": -0.768,
    "net_inr": -778.03
   },
   "2021-12": {
    "trades": 9,
    "sum_r_net": -0.077,
    "net_inr": 23.4
   },
   "2022-01": {
    "trades": 10,
    "sum_r_net": 5.389,
    "net_inr": 5353.36
   },
   "2022-02": {
    "trades": 11,
    "sum_r_net": 4.01,
    "net_inr": 3987.89
   },
   "2022-03": {
    "trades": 7,
    "sum_r_net": -3.065,
    "net_inr": -2672.24
   },
   "2022-04": {
    "trades": 5,
    "sum_r_net": -5.39,
    "net_inr": -5216.95
   },
   "2022-05": {
    "trades": 5,
    "sum_r_net": 0.799,
    "net_inr": 812.54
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
    "trades": 1,
    "sum_r_net": -1.042,
    "net_inr": -1041.27
   },
   "2022-09": {
    "trades": 11,
    "sum_r_net": 1.547,
    "net_inr": 1549.64
   },
   "2022-10": {
    "trades": 8,
    "sum_r_net": 2.069,
    "net_inr": 2143.26
   },
   "2022-11": {
    "trades": 2,
    "sum_r_net": -2.096,
    "net_inr": -2007.17
   },
   "2022-12": {
    "trades": 14,
    "sum_r_net": 0.082,
    "net_inr": 774.21
   },
   "2023-01": {
    "trades": 6,
    "sum_r_net": -2.455,
    "net_inr": -2371.14
   },
   "2023-02": {
    "trades": 8,
    "sum_r_net": -0.064,
    "net_inr": -76.54
   },
   "2023-03": {
    "trades": 13,
    "sum_r_net": -1.708,
    "net_inr": -1701.81
   },
   "2023-04": {
    "trades": 6,
    "sum_r_net": 2.192,
    "net_inr": 2172.35
   },
   "2023-05": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-06": {
    "trades": 9,
    "sum_r_net": 9.405,
    "net_inr": 9030.08
   },
   "2023-07": {
    "trades": 10,
    "sum_r_net": 9.587,
    "net_inr": 9270.3
   },
   "2023-08": {
    "trades": 14,
    "sum_r_net": -3.07,
    "net_inr": -2676.73
   },
   "2023-09": {
    "trades": 5,
    "sum_r_net": 0.955,
    "net_inr": 971.0
   },
   "2023-10": {
    "trades": 12,
    "sum_r_net": 2.042,
    "net_inr": 1954.04
   },
   "2023-11": {
    "trades": 8,
    "sum_r_net": 3.659,
    "net_inr": 3418.7
   },
   "2023-12": {
    "trades": 12,
    "sum_r_net": 4.769,
    "net_inr": 4539.33
   },
   "2024-01": {
    "trades": 10,
    "sum_r_net": 5.41,
    "net_inr": 5395.97
   },
   "2024-02": {
    "trades": 8,
    "sum_r_net": 6.115,
    "net_inr": 5935.63
   },
   "2024-03": {
    "trades": 16,
    "sum_r_net": -4.867,
    "net_inr": -4846.33
   },
   "2024-04": {
    "trades": 5,
    "sum_r_net": -1.503,
    "net_inr": -1479.98
   },
   "2024-05": {
    "trades": 14,
    "sum_r_net": -1.595,
    "net_inr": -1350.09
   },
   "2024-06": {
    "trades": 11,
    "sum_r_net": -7.796,
    "net_inr": -7557.81
   },
   "2024-07": {
    "trades": 4,
    "sum_r_net": 0.843,
    "net_inr": 758.72
   },
   "2024-08": {
    "trades": 11,
    "sum_r_net": 5.639,
    "net_inr": 5133.04
   },
   "2024-09": {
    "trades": 7,
    "sum_r_net": -0.266,
    "net_inr": -224.38
   },
   "2024-10": {
    "trades": 16,
    "sum_r_net": -2.791,
    "net_inr": -3315.14
   },
   "2024-11": {
    "trades": 8,
    "sum_r_net": -4.484,
    "net_inr": -3958.91
   },
   "2024-12": {
    "trades": 7,
    "sum_r_net": -1.796,
    "net_inr": -1650.81
   },
   "2025-01": {
    "trades": 7,
    "sum_r_net": 3.098,
    "net_inr": 2840.82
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
    "trades": 11,
    "sum_r_net": -0.826,
    "net_inr": -954.22
   },
   "2025-07": {
    "trades": 13,
    "sum_r_net": 3.584,
    "net_inr": 3483.5
   },
   "2025-08": {
    "trades": 6,
    "sum_r_net": -0.05,
    "net_inr": -59.34
   },
   "2025-09": {
    "trades": 10,
    "sum_r_net": -1.312,
    "net_inr": -1306.95
   },
   "2025-10": {
    "trades": 7,
    "sum_r_net": 0.431,
    "net_inr": 431.92
   }
  }
 },
 "skipped_entries": {
  "total": 11,
  "by_reason": {
   "below 1 share by risk or capital": 11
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
  "checked": 507,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 507,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "residual_momentum@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 10,
  "values_compared": 3847918,
  "engine_trades_compared": 5502
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
