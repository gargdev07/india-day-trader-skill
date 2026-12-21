# mom2_lowvol@1: revision_development stage

Experiment E00499, 2026-12-13. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 347 | yes |
| average net R | > 0.0 | 1.0262 | yes |
| profit factor (net) | >= 1.1 | 3.278 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 347,
 "win_rate": 0.5706,
 "avg_r": 1.0659,
 "avg_r_net": 1.0262,
 "sum_r_net": 356.08,
 "profit_factor": 3.278,
 "max_drawdown_r": 35.96,
 "net_inr": 342757.01,
 "costs_inr": 13025.34,
 "avg_hold_days": 80.1,
 "data_ended": 14,
 "by_year": {
  "2020": {
   "trades": 36,
   "avg_r_net": 3.5398
  },
  "2021": {
   "trades": 53,
   "avg_r_net": 1.8433
  },
  "2022": {
   "trades": 64,
   "avg_r_net": 0.6893
  },
  "2023": {
   "trades": 69,
   "avg_r_net": 0.9695
  },
  "2024": {
   "trades": 61,
   "avg_r_net": 0.2157
  },
  "2025": {
   "trades": 64,
   "avg_r_net": 0.106
  }
 },
 "performance": {
  "trades": 347,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 1.825,
  "sortino": 6.273,
  "recovery_factor": 9.902,
  "worst_trade_r": -6.5413,
  "tail_loss_5pct_r": -3.2574,
  "worst_month_r": -20.341,
  "round_trips_per_year": 65.0,
  "turnover_inr_per_year": 1298491.0,
  "cost_to_gross_profit": 0.0261,
  "cost_to_total_gross": 0.0366,
  "exposure": 0.9995,
  "avg_open_positions": 14.43,
  "max_consecutive_losses": 9,
  "positive_months": 0.7812,
  "monthly": {
   "2020-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-08": {
    "trades": 6,
    "sum_r_net": 3.849,
    "net_inr": 3271.68
   },
   "2020-09": {
    "trades": 4,
    "sum_r_net": 2.468,
    "net_inr": 2232.21
   },
   "2020-10": {
    "trades": 3,
    "sum_r_net": 4.591,
    "net_inr": 4476.48
   },
   "2020-11": {
    "trades": 3,
    "sum_r_net": -1.278,
    "net_inr": -1224.94
   },
   "2020-12": {
    "trades": 5,
    "sum_r_net": 5.777,
    "net_inr": 5747.04
   },
   "2021-01": {
    "trades": 3,
    "sum_r_net": 2.037,
    "net_inr": 2049.5
   },
   "2021-02": {
    "trades": 4,
    "sum_r_net": 2.338,
    "net_inr": 2326.71
   },
   "2021-03": {
    "trades": 6,
    "sum_r_net": 45.129,
    "net_inr": 44162.73
   },
   "2021-04": {
    "trades": 5,
    "sum_r_net": 4.367,
    "net_inr": 3861.05
   },
   "2021-05": {
    "trades": 5,
    "sum_r_net": 19.218,
    "net_inr": 18681.76
   },
   "2021-06": {
    "trades": 3,
    "sum_r_net": 1.46,
    "net_inr": 1362.77
   },
   "2021-07": {
    "trades": 5,
    "sum_r_net": 41.59,
    "net_inr": 40912.6
   },
   "2021-08": {
    "trades": 4,
    "sum_r_net": 5.655,
    "net_inr": 5557.15
   },
   "2021-09": {
    "trades": 3,
    "sum_r_net": 23.573,
    "net_inr": 22618.59
   },
   "2021-10": {
    "trades": 8,
    "sum_r_net": 8.227,
    "net_inr": 8158.68
   },
   "2021-11": {
    "trades": 2,
    "sum_r_net": 6.792,
    "net_inr": 6659.49
   },
   "2021-12": {
    "trades": 5,
    "sum_r_net": -4.129,
    "net_inr": -3936.48
   },
   "2022-01": {
    "trades": 5,
    "sum_r_net": 2.262,
    "net_inr": 1812.46
   },
   "2022-02": {
    "trades": 4,
    "sum_r_net": 20.677,
    "net_inr": 16852.71
   },
   "2022-03": {
    "trades": 7,
    "sum_r_net": 0.374,
    "net_inr": 47.09
   },
   "2022-04": {
    "trades": 4,
    "sum_r_net": 5.375,
    "net_inr": 4465.63
   },
   "2022-05": {
    "trades": 4,
    "sum_r_net": 0.458,
    "net_inr": 303.48
   },
   "2022-06": {
    "trades": 5,
    "sum_r_net": 4.28,
    "net_inr": 4263.59
   },
   "2022-07": {
    "trades": 4,
    "sum_r_net": -2.888,
    "net_inr": -2910.79
   },
   "2022-08": {
    "trades": 8,
    "sum_r_net": -1.383,
    "net_inr": -1468.04
   },
   "2022-09": {
    "trades": 7,
    "sum_r_net": 28.568,
    "net_inr": 27312.16
   },
   "2022-10": {
    "trades": 7,
    "sum_r_net": 1.808,
    "net_inr": 1871.08
   },
   "2022-11": {
    "trades": 5,
    "sum_r_net": 1.02,
    "net_inr": 992.72
   },
   "2022-12": {
    "trades": 5,
    "sum_r_net": -2.026,
    "net_inr": -1961.86
   },
   "2023-01": {
    "trades": 5,
    "sum_r_net": 4.363,
    "net_inr": 4099.62
   },
   "2023-02": {
    "trades": 6,
    "sum_r_net": 10.14,
    "net_inr": 10182.62
   },
   "2023-03": {
    "trades": 6,
    "sum_r_net": -8.427,
    "net_inr": -8409.42
   },
   "2023-04": {
    "trades": 5,
    "sum_r_net": -0.746,
    "net_inr": -669.74
   },
   "2023-05": {
    "trades": 4,
    "sum_r_net": 0.725,
    "net_inr": 740.9
   },
   "2023-06": {
    "trades": 6,
    "sum_r_net": 10.764,
    "net_inr": 9685.55
   },
   "2023-07": {
    "trades": 6,
    "sum_r_net": 2.25,
    "net_inr": 2280.08
   },
   "2023-08": {
    "trades": 5,
    "sum_r_net": 12.868,
    "net_inr": 12700.87
   },
   "2023-09": {
    "trades": 8,
    "sum_r_net": 6.396,
    "net_inr": 6097.47
   },
   "2023-10": {
    "trades": 5,
    "sum_r_net": 0.449,
    "net_inr": 429.32
   },
   "2023-11": {
    "trades": 5,
    "sum_r_net": 5.545,
    "net_inr": 5310.73
   },
   "2023-12": {
    "trades": 8,
    "sum_r_net": 29.107,
    "net_inr": 28455.68
   },
   "2024-01": {
    "trades": 3,
    "sum_r_net": 2.407,
    "net_inr": 2393.11
   },
   "2024-02": {
    "trades": 7,
    "sum_r_net": 15.207,
    "net_inr": 15875.86
   },
   "2024-03": {
    "trades": 10,
    "sum_r_net": 11.601,
    "net_inr": 10878.67
   },
   "2024-04": {
    "trades": 5,
    "sum_r_net": 3.17,
    "net_inr": 3158.09
   },
   "2024-05": {
    "trades": 4,
    "sum_r_net": 9.607,
    "net_inr": 9559.86
   },
   "2024-06": {
    "trades": 4,
    "sum_r_net": 0.706,
    "net_inr": 484.84
   },
   "2024-07": {
    "trades": 4,
    "sum_r_net": -1.42,
    "net_inr": -1406.54
   },
   "2024-08": {
    "trades": 5,
    "sum_r_net": 4.458,
    "net_inr": 4452.17
   },
   "2024-09": {
    "trades": 3,
    "sum_r_net": 2.779,
    "net_inr": 3016.51
   },
   "2024-10": {
    "trades": 5,
    "sum_r_net": 1.766,
    "net_inr": 2079.79
   },
   "2024-11": {
    "trades": 7,
    "sum_r_net": 3.466,
    "net_inr": 3646.53
   },
   "2024-12": {
    "trades": 5,
    "sum_r_net": -2.7,
    "net_inr": -2571.08
   },
   "2025-01": {
    "trades": 6,
    "sum_r_net": -2.007,
    "net_inr": -1995.97
   },
   "2025-02": {
    "trades": 8,
    "sum_r_net": -8.3,
    "net_inr": -7577.89
   },
   "2025-03": {
    "trades": 9,
    "sum_r_net": -20.341,
    "net_inr": -18435.56
   },
   "2025-04": {
    "trades": 5,
    "sum_r_net": 0.684,
    "net_inr": 764.41
   },
   "2025-05": {
    "trades": 7,
    "sum_r_net": 6.856,
    "net_inr": 6773.9
   },
   "2025-06": {
    "trades": 8,
    "sum_r_net": 2.358,
    "net_inr": 1995.95
   },
   "2025-07": {
    "trades": 5,
    "sum_r_net": 8.509,
    "net_inr": 7645.3
   },
   "2025-08": {
    "trades": 4,
    "sum_r_net": -1.896,
    "net_inr": -1835.0
   },
   "2025-09": {
    "trades": 7,
    "sum_r_net": 1.912,
    "net_inr": 1126.42
   },
   "2025-10": {
    "trades": 18,
    "sum_r_net": 13.639,
    "net_inr": 13326.71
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
  "checked": 347,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 347,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "mom2_lowvol@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 10,
  "values_compared": 2880487,
  "engine_trades_compared": 3264
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
