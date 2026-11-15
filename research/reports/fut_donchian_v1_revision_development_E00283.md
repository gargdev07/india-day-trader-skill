# fut_donchian@1: revision_development stage

Experiment E00283, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 67 | **no** |
| average net R | > 0.0 | -0.2258 | **no** |
| profit factor (net) | >= 1.1 | 0.649 | **no** |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 67,
 "win_rate": 0.2985,
 "avg_r": -0.2042,
 "avg_r_net": -0.2258,
 "sum_r_net": -15.13,
 "profit_factor": 0.649,
 "max_drawdown_r": 24.16,
 "net_inr": -288348.63,
 "costs_inr": 25199.03,
 "avg_hold_days": 32.1,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 7,
   "avg_r_net": 0.9929
  },
  "2021": {
   "trades": 11,
   "avg_r_net": -0.1055
  },
  "2022": {
   "trades": 12,
   "avg_r_net": -0.4801
  },
  "2023": {
   "trades": 12,
   "avg_r_net": -0.0317
  },
  "2024": {
   "trades": 16,
   "avg_r_net": -0.8478
  },
  "2025": {
   "trades": 9,
   "avg_r_net": -0.1347
  }
 },
 "performance": {
  "trades": 67,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.462,
  "sortino": -0.756,
  "recovery_factor": -0.626,
  "worst_trade_r": -1.5872,
  "tail_loss_5pct_r": -1.3953,
  "worst_month_r": -4.069,
  "round_trips_per_year": 12.6,
  "turnover_inr_per_year": 33816619.0,
  "cost_to_gross_profit": 0.0471,
  "cost_to_total_gross": null,
  "exposure": 0.704,
  "avg_open_positions": 1.137,
  "max_consecutive_losses": 11,
  "positive_months": 0.1875,
  "monthly": {
   "2020-07": {
    "trades": 2,
    "sum_r_net": -2.031,
    "net_inr": -63560.06
   },
   "2020-08": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-09": {
    "trades": 2,
    "sum_r_net": 0.44,
    "net_inr": 7125.03
   },
   "2020-10": {
    "trades": 1,
    "sum_r_net": -1.01,
    "net_inr": -31734.68
   },
   "2020-11": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-12": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2021-01": {
    "trades": 2,
    "sum_r_net": 9.551,
    "net_inr": 190610.24
   },
   "2021-02": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2021-03": {
    "trades": 2,
    "sum_r_net": -0.117,
    "net_inr": 1354.62
   },
   "2021-04": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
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
    "trades": 3,
    "sum_r_net": -1.081,
    "net_inr": -15012.17
   },
   "2021-08": {
    "trades": 1,
    "sum_r_net": -1.033,
    "net_inr": -14782.13
   },
   "2021-09": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2021-10": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2021-11": {
    "trades": 2,
    "sum_r_net": 4.148,
    "net_inr": 47670.23
   },
   "2021-12": {
    "trades": 2,
    "sum_r_net": -2.05,
    "net_inr": -35288.75
   },
   "2022-01": {
    "trades": 2,
    "sum_r_net": -2.051,
    "net_inr": -33435.8
   },
   "2022-02": {
    "trades": 1,
    "sum_r_net": -1.012,
    "net_inr": -20958.99
   },
   "2022-03": {
    "trades": 2,
    "sum_r_net": -2.199,
    "net_inr": -56834.97
   },
   "2022-04": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-05": {
    "trades": 2,
    "sum_r_net": -2.056,
    "net_inr": -45043.51
   },
   "2022-06": {
    "trades": 1,
    "sum_r_net": -1.587,
    "net_inr": -33785.24
   },
   "2022-07": {
    "trades": 1,
    "sum_r_net": -1.034,
    "net_inr": -18009.26
   },
   "2022-08": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-09": {
    "trades": 2,
    "sum_r_net": 2.619,
    "net_inr": 37762.0
   },
   "2022-10": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-11": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-12": {
    "trades": 2,
    "sum_r_net": 0.533,
    "net_inr": 7398.16
   },
   "2023-01": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-02": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-03": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-04": {
    "trades": 2,
    "sum_r_net": 1.234,
    "net_inr": 15450.05
   },
   "2023-05": {
    "trades": 1,
    "sum_r_net": -1.034,
    "net_inr": -8145.42
   },
   "2023-06": {
    "trades": 1,
    "sum_r_net": 0.87,
    "net_inr": 9211.17
   },
   "2023-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-08": {
    "trades": 2,
    "sum_r_net": 1.223,
    "net_inr": 9726.39
   },
   "2023-09": {
    "trades": 1,
    "sum_r_net": -1.04,
    "net_inr": -6729.92
   },
   "2023-10": {
    "trades": 1,
    "sum_r_net": -1.032,
    "net_inr": -8466.77
   },
   "2023-11": {
    "trades": 2,
    "sum_r_net": -1.131,
    "net_inr": -10118.36
   },
   "2023-12": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2024-01": {
    "trades": 2,
    "sum_r_net": 0.531,
    "net_inr": 4217.93
   },
   "2024-02": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2024-03": {
    "trades": 1,
    "sum_r_net": -1.024,
    "net_inr": -11253.41
   },
   "2024-04": {
    "trades": 2,
    "sum_r_net": -2.635,
    "net_inr": -27789.76
   },
   "2024-05": {
    "trades": 3,
    "sum_r_net": -3.108,
    "net_inr": -33631.52
   },
   "2024-06": {
    "trades": 4,
    "sum_r_net": -4.069,
    "net_inr": -63775.62
   },
   "2024-07": {
    "trades": 1,
    "sum_r_net": -0.112,
    "net_inr": -2418.08
   },
   "2024-08": {
    "trades": 1,
    "sum_r_net": 0.534,
    "net_inr": 9149.96
   },
   "2024-09": {
    "trades": 1,
    "sum_r_net": -1.026,
    "net_inr": -14932.62
   },
   "2024-10": {
    "trades": 1,
    "sum_r_net": -0.638,
    "net_inr": -8093.92
   },
   "2024-11": {
    "trades": 1,
    "sum_r_net": -1.04,
    "net_inr": -25056.83
   },
   "2024-12": {
    "trades": 1,
    "sum_r_net": -0.446,
    "net_inr": -6507.02
   },
   "2025-01": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-02": {
    "trades": 1,
    "sum_r_net": -0.063,
    "net_inr": -1360.1
   },
   "2025-03": {
    "trades": 2,
    "sum_r_net": 0.043,
    "net_inr": -23308.86
   },
   "2025-04": {
    "trades": 1,
    "sum_r_net": -1.359,
    "net_inr": -59963.41
   },
   "2025-05": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-06": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-07": {
    "trades": 2,
    "sum_r_net": 2.478,
    "net_inr": 119743.9
   },
   "2025-08": {
    "trades": 1,
    "sum_r_net": -1.036,
    "net_inr": -26954.82
   },
   "2025-09": {
    "trades": 1,
    "sum_r_net": -1.029,
    "net_inr": -32819.48
   },
   "2025-10": {
    "trades": 1,
    "sum_r_net": -0.247,
    "net_inr": -7996.83
   }
  }
 },
 "fill_audit": {
  "clean": true,
  "checked": 67,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 67,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "fut_donchian@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 115,
  "values_compared": 212393,
  "engine_trades_compared": 692
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
