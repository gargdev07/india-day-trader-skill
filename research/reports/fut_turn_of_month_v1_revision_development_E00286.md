# fut_turn_of_month@1: revision_development stage

Experiment E00286, 2026-11-16. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 114 | yes |
| average net R | > 0.0 | 0.1565 | yes |
| profit factor (net) | >= 1.1 | 1.539 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 114,
 "win_rate": 0.5526,
 "avg_r": 0.1681,
 "avg_r_net": 0.1565,
 "sum_r_net": 17.84,
 "profit_factor": 1.539,
 "max_drawdown_r": 8.46,
 "net_inr": 225752.16,
 "costs_inr": 23628.58,
 "avg_hold_days": 6.7,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 12,
   "avg_r_net": 0.3221
  },
  "2021": {
   "trades": 22,
   "avg_r_net": 0.1693
  },
  "2022": {
   "trades": 20,
   "avg_r_net": 0.4044
  },
  "2023": {
   "trades": 20,
   "avg_r_net": 0.3757
  },
  "2024": {
   "trades": 22,
   "avg_r_net": -0.0902
  },
  "2025": {
   "trades": 18,
   "avg_r_net": -0.1871
  }
 },
 "performance": {
  "trades": 114,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.648,
  "sortino": 1.089,
  "recovery_factor": 2.108,
  "worst_trade_r": -1.267,
  "tail_loss_5pct_r": -1.0835,
  "worst_month_r": -3.055,
  "round_trips_per_year": 21.4,
  "turnover_inr_per_year": 31388136.0,
  "cost_to_gross_profit": 0.0284,
  "cost_to_total_gross": 0.0947,
  "exposure": 0.2335,
  "avg_open_positions": 0.453,
  "max_consecutive_losses": 6,
  "positive_months": 0.4688,
  "monthly": {
   "2020-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-08": {
    "trades": 2,
    "sum_r_net": -1.406,
    "net_inr": -28496.16
   },
   "2020-09": {
    "trades": 2,
    "sum_r_net": -0.184,
    "net_inr": -2153.58
   },
   "2020-10": {
    "trades": 3,
    "sum_r_net": 2.022,
    "net_inr": 52800.28
   },
   "2020-11": {
    "trades": 1,
    "sum_r_net": 0.822,
    "net_inr": 22853.92
   },
   "2020-12": {
    "trades": 2,
    "sum_r_net": 1.547,
    "net_inr": 27759.73
   },
   "2021-01": {
    "trades": 2,
    "sum_r_net": 1.065,
    "net_inr": 17014.83
   },
   "2021-02": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2021-03": {
    "trades": 2,
    "sum_r_net": 2.057,
    "net_inr": 36806.82
   },
   "2021-04": {
    "trades": 2,
    "sum_r_net": -0.483,
    "net_inr": -13903.19
   },
   "2021-05": {
    "trades": 2,
    "sum_r_net": -0.079,
    "net_inr": -1591.21
   },
   "2021-06": {
    "trades": 2,
    "sum_r_net": 2.032,
    "net_inr": 31307.43
   },
   "2021-07": {
    "trades": 3,
    "sum_r_net": -1.59,
    "net_inr": -17780.2
   },
   "2021-08": {
    "trades": 1,
    "sum_r_net": 1.108,
    "net_inr": 17332.25
   },
   "2021-09": {
    "trades": 3,
    "sum_r_net": 2.604,
    "net_inr": 27482.95
   },
   "2021-10": {
    "trades": 3,
    "sum_r_net": -3.055,
    "net_inr": -45276.2
   },
   "2021-11": {
    "trades": 2,
    "sum_r_net": -2.032,
    "net_inr": -33374.29
   },
   "2021-12": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-01": {
    "trades": 2,
    "sum_r_net": 3.163,
    "net_inr": 56503.82
   },
   "2022-02": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-03": {
    "trades": 2,
    "sum_r_net": -1.768,
    "net_inr": -40434.49
   },
   "2022-04": {
    "trades": 2,
    "sum_r_net": 2.099,
    "net_inr": 45683.62
   },
   "2022-05": {
    "trades": 2,
    "sum_r_net": -1.463,
    "net_inr": -25726.1
   },
   "2022-06": {
    "trades": 2,
    "sum_r_net": 0.425,
    "net_inr": 8210.85
   },
   "2022-07": {
    "trades": 2,
    "sum_r_net": 0.032,
    "net_inr": 831.38
   },
   "2022-08": {
    "trades": 2,
    "sum_r_net": 3.815,
    "net_inr": 48440.42
   },
   "2022-09": {
    "trades": 2,
    "sum_r_net": 2.289,
    "net_inr": 31555.38
   },
   "2022-10": {
    "trades": 2,
    "sum_r_net": 1.458,
    "net_inr": 25839.76
   },
   "2022-11": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-12": {
    "trades": 2,
    "sum_r_net": 1.296,
    "net_inr": 11382.27
   },
   "2023-01": {
    "trades": 2,
    "sum_r_net": -0.095,
    "net_inr": -919.93
   },
   "2023-02": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-03": {
    "trades": 2,
    "sum_r_net": 1.003,
    "net_inr": 12780.19
   },
   "2023-04": {
    "trades": 2,
    "sum_r_net": 2.102,
    "net_inr": 30304.23
   },
   "2023-05": {
    "trades": 2,
    "sum_r_net": 2.812,
    "net_inr": 23183.12
   },
   "2023-06": {
    "trades": 2,
    "sum_r_net": -0.021,
    "net_inr": -68.85
   },
   "2023-07": {
    "trades": 3,
    "sum_r_net": 2.406,
    "net_inr": 16661.53
   },
   "2023-08": {
    "trades": 1,
    "sum_r_net": -1.035,
    "net_inr": -7854.79
   },
   "2023-09": {
    "trades": 2,
    "sum_r_net": 0.626,
    "net_inr": 4317.58
   },
   "2023-10": {
    "trades": 2,
    "sum_r_net": -1.47,
    "net_inr": -13074.93
   },
   "2023-11": {
    "trades": 2,
    "sum_r_net": 1.619,
    "net_inr": 16476.34
   },
   "2023-12": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2024-01": {
    "trades": 2,
    "sum_r_net": -0.529,
    "net_inr": -6058.25
   },
   "2024-02": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2024-03": {
    "trades": 2,
    "sum_r_net": 1.236,
    "net_inr": 17439.1
   },
   "2024-04": {
    "trades": 2,
    "sum_r_net": 1.562,
    "net_inr": 18823.46
   },
   "2024-05": {
    "trades": 2,
    "sum_r_net": -0.043,
    "net_inr": 398.92
   },
   "2024-06": {
    "trades": 2,
    "sum_r_net": -2.048,
    "net_inr": -22667.61
   },
   "2024-07": {
    "trades": 2,
    "sum_r_net": 1.12,
    "net_inr": 13728.29
   },
   "2024-08": {
    "trades": 2,
    "sum_r_net": -2.044,
    "net_inr": -31143.53
   },
   "2024-09": {
    "trades": 2,
    "sum_r_net": 0.321,
    "net_inr": 3713.76
   },
   "2024-10": {
    "trades": 2,
    "sum_r_net": -2.298,
    "net_inr": -32926.16
   },
   "2024-11": {
    "trades": 2,
    "sum_r_net": -0.575,
    "net_inr": -3996.61
   },
   "2024-12": {
    "trades": 2,
    "sum_r_net": 0.815,
    "net_inr": 17452.64
   },
   "2025-01": {
    "trades": 2,
    "sum_r_net": -0.029,
    "net_inr": -2361.0
   },
   "2025-02": {
    "trades": 2,
    "sum_r_net": 1.789,
    "net_inr": 74395.74
   },
   "2025-03": {
    "trades": 2,
    "sum_r_net": -1.223,
    "net_inr": -44286.09
   },
   "2025-04": {
    "trades": 2,
    "sum_r_net": -0.971,
    "net_inr": -35500.9
   },
   "2025-05": {
    "trades": 2,
    "sum_r_net": 0.054,
    "net_inr": 3737.49
   },
   "2025-06": {
    "trades": 2,
    "sum_r_net": -0.129,
    "net_inr": -8851.5
   },
   "2025-07": {
    "trades": 2,
    "sum_r_net": 0.53,
    "net_inr": 20775.08
   },
   "2025-08": {
    "trades": 2,
    "sum_r_net": -0.981,
    "net_inr": -31075.08
   },
   "2025-09": {
    "trades": 4,
    "sum_r_net": -2.436,
    "net_inr": -60720.37
   },
   "2025-10": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   }
  }
 },
 "fill_audit": {
  "clean": true,
  "checked": 114,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 114,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "fut_turn_of_month@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 40,
  "values_compared": 39236,
  "engine_trades_compared": 1156
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
