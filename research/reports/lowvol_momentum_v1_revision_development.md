# lowvol_momentum@1: revision_development stage

Experiment E00294, 2026-11-16. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 503 | yes |
| average net R | > 0.0 | 0.1619 | yes |
| profit factor (net) | >= 1.1 | 1.482 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 503,
 "win_rate": 0.5229,
 "avg_r": 0.2049,
 "avg_r_net": 0.1619,
 "sum_r_net": 81.41,
 "profit_factor": 1.482,
 "max_drawdown_r": 24.63,
 "net_inr": 76362.54,
 "costs_inr": 20048.44,
 "avg_hold_days": 25.6,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 49,
   "avg_r_net": 0.3926
  },
  "2021": {
   "trades": 117,
   "avg_r_net": 0.2731
  },
  "2022": {
   "trades": 65,
   "avg_r_net": -0.3004
  },
  "2023": {
   "trades": 110,
   "avg_r_net": 0.3686
  },
  "2024": {
   "trades": 114,
   "avg_r_net": 0.0655
  },
  "2025": {
   "trades": 48,
   "avg_r_net": 0.0361
  }
 },
 "performance": {
  "trades": 503,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 1.054,
  "sortino": 2.608,
  "recovery_factor": 3.305,
  "worst_trade_r": -1.4696,
  "tail_loss_5pct_r": -1.0923,
  "worst_month_r": -6.526,
  "round_trips_per_year": 94.3,
  "turnover_inr_per_year": 2113261.0,
  "cost_to_gross_profit": 0.0821,
  "cost_to_total_gross": 0.2079,
  "exposure": 0.8014,
  "avg_open_positions": 6.857,
  "max_consecutive_losses": 9,
  "positive_months": 0.4688,
  "monthly": {
   "2020-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-08": {
    "trades": 1,
    "sum_r_net": -1.04,
    "net_inr": -1014.07
   },
   "2020-09": {
    "trades": 9,
    "sum_r_net": -0.577,
    "net_inr": -507.52
   },
   "2020-10": {
    "trades": 11,
    "sum_r_net": 5.761,
    "net_inr": 5595.25
   },
   "2020-11": {
    "trades": 8,
    "sum_r_net": -1.284,
    "net_inr": -1379.79
   },
   "2020-12": {
    "trades": 10,
    "sum_r_net": 6.946,
    "net_inr": 6494.14
   },
   "2021-01": {
    "trades": 13,
    "sum_r_net": 6.284,
    "net_inr": 6237.95
   },
   "2021-02": {
    "trades": 7,
    "sum_r_net": -2.107,
    "net_inr": -1926.25
   },
   "2021-03": {
    "trades": 12,
    "sum_r_net": -3.192,
    "net_inr": -2836.68
   },
   "2021-04": {
    "trades": 9,
    "sum_r_net": 1.973,
    "net_inr": 1799.73
   },
   "2021-05": {
    "trades": 9,
    "sum_r_net": 5.597,
    "net_inr": 5296.03
   },
   "2021-06": {
    "trades": 10,
    "sum_r_net": 1.494,
    "net_inr": 1321.08
   },
   "2021-07": {
    "trades": 10,
    "sum_r_net": 5.23,
    "net_inr": 4732.85
   },
   "2021-08": {
    "trades": 14,
    "sum_r_net": 10.405,
    "net_inr": 9941.89
   },
   "2021-09": {
    "trades": 8,
    "sum_r_net": 8.429,
    "net_inr": 8353.86
   },
   "2021-10": {
    "trades": 7,
    "sum_r_net": 4.122,
    "net_inr": 3552.46
   },
   "2021-11": {
    "trades": 11,
    "sum_r_net": -0.35,
    "net_inr": -240.21
   },
   "2021-12": {
    "trades": 7,
    "sum_r_net": -2.144,
    "net_inr": -1546.62
   },
   "2022-01": {
    "trades": 17,
    "sum_r_net": -1.686,
    "net_inr": -931.79
   },
   "2022-02": {
    "trades": 5,
    "sum_r_net": -2.942,
    "net_inr": -2759.56
   },
   "2022-03": {
    "trades": 6,
    "sum_r_net": -1.258,
    "net_inr": -1003.09
   },
   "2022-04": {
    "trades": 6,
    "sum_r_net": -6.526,
    "net_inr": -5958.49
   },
   "2022-05": {
    "trades": 3,
    "sum_r_net": -0.157,
    "net_inr": -79.39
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
    "sum_r_net": -1.047,
    "net_inr": -912.54
   },
   "2022-09": {
    "trades": 14,
    "sum_r_net": 5.332,
    "net_inr": 4587.03
   },
   "2022-10": {
    "trades": 4,
    "sum_r_net": 0.665,
    "net_inr": 512.44
   },
   "2022-11": {
    "trades": 3,
    "sum_r_net": -3.148,
    "net_inr": -2945.96
   },
   "2022-12": {
    "trades": 11,
    "sum_r_net": -2.242,
    "net_inr": -2192.85
   },
   "2023-01": {
    "trades": 9,
    "sum_r_net": -5.041,
    "net_inr": -4899.65
   },
   "2023-02": {
    "trades": 7,
    "sum_r_net": 1.795,
    "net_inr": 1785.26
   },
   "2023-03": {
    "trades": 12,
    "sum_r_net": -0.867,
    "net_inr": -916.57
   },
   "2023-04": {
    "trades": 7,
    "sum_r_net": 1.301,
    "net_inr": 1276.93
   },
   "2023-05": {
    "trades": 3,
    "sum_r_net": -3.169,
    "net_inr": -3089.72
   },
   "2023-06": {
    "trades": 7,
    "sum_r_net": 8.569,
    "net_inr": 8272.18
   },
   "2023-07": {
    "trades": 11,
    "sum_r_net": 11.993,
    "net_inr": 11653.78
   },
   "2023-08": {
    "trades": 11,
    "sum_r_net": 6.553,
    "net_inr": 5615.06
   },
   "2023-09": {
    "trades": 9,
    "sum_r_net": 2.503,
    "net_inr": 2398.3
   },
   "2023-10": {
    "trades": 13,
    "sum_r_net": -1.709,
    "net_inr": -1689.78
   },
   "2023-11": {
    "trades": 7,
    "sum_r_net": -2.014,
    "net_inr": -1954.21
   },
   "2023-12": {
    "trades": 10,
    "sum_r_net": 7.231,
    "net_inr": 6880.67
   },
   "2024-01": {
    "trades": 11,
    "sum_r_net": 10.428,
    "net_inr": 10063.99
   },
   "2024-02": {
    "trades": 8,
    "sum_r_net": 9.786,
    "net_inr": 9159.52
   },
   "2024-03": {
    "trades": 13,
    "sum_r_net": 6.547,
    "net_inr": 6135.84
   },
   "2024-04": {
    "trades": 9,
    "sum_r_net": 0.06,
    "net_inr": -327.23
   },
   "2024-05": {
    "trades": 13,
    "sum_r_net": 0.598,
    "net_inr": -426.06
   },
   "2024-06": {
    "trades": 14,
    "sum_r_net": -3.349,
    "net_inr": -3409.95
   },
   "2024-07": {
    "trades": 4,
    "sum_r_net": -2.338,
    "net_inr": -1535.93
   },
   "2024-08": {
    "trades": 7,
    "sum_r_net": 4.206,
    "net_inr": 4157.69
   },
   "2024-09": {
    "trades": 11,
    "sum_r_net": -0.954,
    "net_inr": -1618.53
   },
   "2024-10": {
    "trades": 12,
    "sum_r_net": -0.946,
    "net_inr": -1344.41
   },
   "2024-11": {
    "trades": 6,
    "sum_r_net": -4.0,
    "net_inr": -3681.02
   },
   "2024-12": {
    "trades": 7,
    "sum_r_net": 0.46,
    "net_inr": 577.65
   },
   "2025-01": {
    "trades": 8,
    "sum_r_net": -0.498,
    "net_inr": -608.0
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
    "sum_r_net": -2.084,
    "net_inr": -2002.33
   },
   "2025-06": {
    "trades": 9,
    "sum_r_net": -2.522,
    "net_inr": -2695.33
   },
   "2025-07": {
    "trades": 12,
    "sum_r_net": 4.397,
    "net_inr": 4094.65
   },
   "2025-08": {
    "trades": 8,
    "sum_r_net": 0.102,
    "net_inr": 370.53
   },
   "2025-09": {
    "trades": 9,
    "sum_r_net": 0.069,
    "net_inr": 183.11
   },
   "2025-10": {
    "trades": 8,
    "sum_r_net": 1.771,
    "net_inr": 1746.2
   }
  }
 },
 "skipped_entries": {
  "total": 17,
  "by_reason": {
   "below 1 share by risk or capital": 17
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
  "checked": 503,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 503,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "lowvol_momentum@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 10,
  "values_compared": 3847918,
  "engine_trades_compared": 5438
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
