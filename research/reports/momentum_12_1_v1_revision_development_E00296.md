# momentum_12_1@1: revision_development stage

Experiment E00296, 2026-11-16. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 508 | yes |
| average net R | > 0.0 | 0.1811 | yes |
| profit factor (net) | >= 1.1 | 1.499 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 508,
 "win_rate": 0.4961,
 "avg_r": 0.2148,
 "avg_r_net": 0.1811,
 "sum_r_net": 92.0,
 "profit_factor": 1.499,
 "max_drawdown_r": 20.99,
 "net_inr": 86699.25,
 "costs_inr": 16103.21,
 "avg_hold_days": 25.3,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 50,
   "avg_r_net": 0.672
  },
  "2021": {
   "trades": 119,
   "avg_r_net": 0.1828
  },
  "2022": {
   "trades": 70,
   "avg_r_net": -0.0713
  },
  "2023": {
   "trades": 110,
   "avg_r_net": 0.3575
  },
  "2024": {
   "trades": 113,
   "avg_r_net": -0.0513
  },
  "2025": {
   "trades": 46,
   "avg_r_net": 0.1761
  }
 },
 "performance": {
  "trades": 508,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 1.139,
  "sortino": 2.551,
  "recovery_factor": 4.382,
  "worst_trade_r": -1.3796,
  "tail_loss_5pct_r": -1.1214,
  "worst_month_r": -8.302,
  "round_trips_per_year": 95.2,
  "turnover_inr_per_year": 1421262.0,
  "cost_to_gross_profit": 0.0596,
  "cost_to_total_gross": 0.1566,
  "exposure": 0.8122,
  "avg_open_positions": 6.849,
  "max_consecutive_losses": 16,
  "positive_months": 0.5156,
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
    "sum_r_net": 12.503,
    "net_inr": 12557.69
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
    "sum_r_net": 8.012,
    "net_inr": 7309.5
   },
   "2021-01": {
    "trades": 7,
    "sum_r_net": 5.18,
    "net_inr": 4316.85
   },
   "2021-02": {
    "trades": 10,
    "sum_r_net": -1.589,
    "net_inr": -1983.59
   },
   "2021-03": {
    "trades": 10,
    "sum_r_net": 7.28,
    "net_inr": 7021.63
   },
   "2021-04": {
    "trades": 9,
    "sum_r_net": 5.069,
    "net_inr": 5069.88
   },
   "2021-05": {
    "trades": 12,
    "sum_r_net": 1.037,
    "net_inr": 852.29
   },
   "2021-06": {
    "trades": 11,
    "sum_r_net": 3.648,
    "net_inr": 3629.61
   },
   "2021-07": {
    "trades": 10,
    "sum_r_net": 6.075,
    "net_inr": 5885.12
   },
   "2021-08": {
    "trades": 13,
    "sum_r_net": -3.938,
    "net_inr": -3919.78
   },
   "2021-09": {
    "trades": 6,
    "sum_r_net": 0.094,
    "net_inr": -327.75
   },
   "2021-10": {
    "trades": 8,
    "sum_r_net": -0.803,
    "net_inr": -1441.9
   },
   "2021-11": {
    "trades": 11,
    "sum_r_net": 0.863,
    "net_inr": 908.67
   },
   "2021-12": {
    "trades": 9,
    "sum_r_net": -1.763,
    "net_inr": -1847.57
   },
   "2022-01": {
    "trades": 12,
    "sum_r_net": 3.709,
    "net_inr": 3706.52
   },
   "2022-02": {
    "trades": 13,
    "sum_r_net": -1.917,
    "net_inr": -1597.41
   },
   "2022-03": {
    "trades": 4,
    "sum_r_net": -0.675,
    "net_inr": -663.96
   },
   "2022-04": {
    "trades": 4,
    "sum_r_net": -4.141,
    "net_inr": -4037.49
   },
   "2022-05": {
    "trades": 6,
    "sum_r_net": 3.337,
    "net_inr": 3200.55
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
    "net_inr": -768.13
   },
   "2022-09": {
    "trades": 14,
    "sum_r_net": 6.161,
    "net_inr": 5504.93
   },
   "2022-10": {
    "trades": 5,
    "sum_r_net": 0.874,
    "net_inr": 982.37
   },
   "2022-11": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-12": {
    "trades": 19,
    "sum_r_net": -4.304,
    "net_inr": -4086.8
   },
   "2023-01": {
    "trades": 3,
    "sum_r_net": -2.241,
    "net_inr": -2183.83
   },
   "2023-02": {
    "trades": 11,
    "sum_r_net": -1.558,
    "net_inr": -1557.49
   },
   "2023-03": {
    "trades": 10,
    "sum_r_net": -3.47,
    "net_inr": -3343.1
   },
   "2023-04": {
    "trades": 7,
    "sum_r_net": 0.953,
    "net_inr": 939.6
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
    "sum_r_net": 6.929,
    "net_inr": 6909.36
   },
   "2023-08": {
    "trades": 10,
    "sum_r_net": 12.638,
    "net_inr": 12284.82
   },
   "2023-09": {
    "trades": 14,
    "sum_r_net": 0.004,
    "net_inr": -14.99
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
    "trades": 16,
    "sum_r_net": 1.373,
    "net_inr": 1373.23
   },
   "2024-06": {
    "trades": 9,
    "sum_r_net": 0.854,
    "net_inr": 511.09
   },
   "2024-07": {
    "trades": 6,
    "sum_r_net": -2.271,
    "net_inr": -2246.95
   },
   "2024-08": {
    "trades": 9,
    "sum_r_net": 8.332,
    "net_inr": 8329.07
   },
   "2024-09": {
    "trades": 11,
    "sum_r_net": -1.147,
    "net_inr": -1909.68
   },
   "2024-10": {
    "trades": 12,
    "sum_r_net": -3.584,
    "net_inr": -3427.16
   },
   "2024-11": {
    "trades": 9,
    "sum_r_net": -6.955,
    "net_inr": -6644.9
   },
   "2024-12": {
    "trades": 6,
    "sum_r_net": -3.853,
    "net_inr": -3575.09
   },
   "2025-01": {
    "trades": 5,
    "sum_r_net": 3.761,
    "net_inr": 3484.64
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
    "trades": 10,
    "sum_r_net": 3.868,
    "net_inr": 3561.65
   },
   "2025-07": {
    "trades": 13,
    "sum_r_net": -2.705,
    "net_inr": -2628.86
   },
   "2025-08": {
    "trades": 7,
    "sum_r_net": -0.074,
    "net_inr": 46.31
   },
   "2025-09": {
    "trades": 9,
    "sum_r_net": 6.084,
    "net_inr": 5694.49
   },
   "2025-10": {
    "trades": 7,
    "sum_r_net": 0.93,
    "net_inr": 914.88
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
  "checked": 508,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 508,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "momentum_12_1@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 10,
  "values_compared": 2885941,
  "engine_trades_compared": 5542
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
