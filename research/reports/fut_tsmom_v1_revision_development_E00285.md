# fut_tsmom@1: revision_development stage

Experiment E00285, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 126 | yes |
| average net R | > 0.0 | -0.3391 | **no** |
| profit factor (net) | >= 1.1 | 0.437 | **no** |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 126,
 "win_rate": 0.3254,
 "avg_r": -0.3267,
 "avg_r_net": -0.3391,
 "sum_r_net": -42.73,
 "profit_factor": 0.437,
 "max_drawdown_r": 42.81,
 "net_inr": -1351382.38,
 "costs_inr": 41299.98,
 "avg_hold_days": 22.0,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 10,
   "avg_r_net": -0.5208
  },
  "2021": {
   "trades": 24,
   "avg_r_net": 0.1167
  },
  "2022": {
   "trades": 24,
   "avg_r_net": -0.6879
  },
  "2023": {
   "trades": 24,
   "avg_r_net": -0.0685
  },
  "2024": {
   "trades": 24,
   "avg_r_net": -0.4621
  },
  "2025": {
   "trades": 20,
   "avg_r_net": -0.5539
  }
 },
 "performance": {
  "trades": 126,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -1.797,
  "sortino": -1.786,
  "recovery_factor": -0.998,
  "worst_trade_r": -1.1349,
  "tail_loss_5pct_r": -1.0822,
  "worst_month_r": -4.151,
  "round_trips_per_year": 23.6,
  "turnover_inr_per_year": 55223977.0,
  "cost_to_gross_profit": 0.0511,
  "cost_to_total_gross": null,
  "exposure": 0.8132,
  "avg_open_positions": 1.487,
  "max_consecutive_losses": 10,
  "positive_months": 0.2031,
  "monthly": {
   "2020-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-08": {
    "trades": 2,
    "sum_r_net": -2.04,
    "net_inr": -70680.88
   },
   "2020-09": {
    "trades": 1,
    "sum_r_net": -1.031,
    "net_inr": -20085.19
   },
   "2020-10": {
    "trades": 3,
    "sum_r_net": -1.15,
    "net_inr": -32275.91
   },
   "2020-11": {
    "trades": 2,
    "sum_r_net": -2.02,
    "net_inr": -62803.81
   },
   "2020-12": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2021-01": {
    "trades": 2,
    "sum_r_net": 1.034,
    "net_inr": 7575.7
   },
   "2021-02": {
    "trades": 2,
    "sum_r_net": -0.303,
    "net_inr": -13387.91
   },
   "2021-03": {
    "trades": 3,
    "sum_r_net": 0.102,
    "net_inr": -10952.9
   },
   "2021-04": {
    "trades": 2,
    "sum_r_net": -1.075,
    "net_inr": -45576.75
   },
   "2021-05": {
    "trades": 1,
    "sum_r_net": -0.322,
    "net_inr": -9044.21
   },
   "2021-06": {
    "trades": 2,
    "sum_r_net": 1.816,
    "net_inr": 69012.76
   },
   "2021-07": {
    "trades": 3,
    "sum_r_net": -1.184,
    "net_inr": -20945.9
   },
   "2021-08": {
    "trades": 1,
    "sum_r_net": -0.178,
    "net_inr": -4486.15
   },
   "2021-09": {
    "trades": 2,
    "sum_r_net": 2.97,
    "net_inr": 57566.5
   },
   "2021-10": {
    "trades": 2,
    "sum_r_net": 1.316,
    "net_inr": 21468.96
   },
   "2021-11": {
    "trades": 4,
    "sum_r_net": 0.111,
    "net_inr": -2182.76
   },
   "2021-12": {
    "trades": 1,
    "sum_r_net": -1.008,
    "net_inr": -31133.62
   },
   "2022-01": {
    "trades": 2,
    "sum_r_net": -0.472,
    "net_inr": -8199.22
   },
   "2022-02": {
    "trades": 3,
    "sum_r_net": -0.58,
    "net_inr": -11696.27
   },
   "2022-03": {
    "trades": 1,
    "sum_r_net": -1.008,
    "net_inr": -31982.83
   },
   "2022-04": {
    "trades": 2,
    "sum_r_net": -1.694,
    "net_inr": -56323.34
   },
   "2022-05": {
    "trades": 3,
    "sum_r_net": -2.718,
    "net_inr": -82729.35
   },
   "2022-06": {
    "trades": 1,
    "sum_r_net": -1.009,
    "net_inr": -28187.98
   },
   "2022-07": {
    "trades": 3,
    "sum_r_net": -1.167,
    "net_inr": -24805.06
   },
   "2022-08": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-09": {
    "trades": 4,
    "sum_r_net": -0.945,
    "net_inr": -22464.43
   },
   "2022-10": {
    "trades": 2,
    "sum_r_net": -2.208,
    "net_inr": -57355.07
   },
   "2022-11": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-12": {
    "trades": 4,
    "sum_r_net": -4.151,
    "net_inr": -71543.53
   },
   "2023-01": {
    "trades": 2,
    "sum_r_net": -2.065,
    "net_inr": -37991.47
   },
   "2023-02": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-03": {
    "trades": 4,
    "sum_r_net": -1.67,
    "net_inr": -28877.48
   },
   "2023-04": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-05": {
    "trades": 2,
    "sum_r_net": -0.046,
    "net_inr": 4937.75
   },
   "2023-06": {
    "trades": 2,
    "sum_r_net": 1.522,
    "net_inr": 19995.16
   },
   "2023-07": {
    "trades": 2,
    "sum_r_net": 2.28,
    "net_inr": 30583.49
   },
   "2023-08": {
    "trades": 4,
    "sum_r_net": -1.671,
    "net_inr": -23244.27
   },
   "2023-09": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-10": {
    "trades": 4,
    "sum_r_net": -2.806,
    "net_inr": -37999.64
   },
   "2023-11": {
    "trades": 1,
    "sum_r_net": -1.016,
    "net_inr": -17103.15
   },
   "2023-12": {
    "trades": 2,
    "sum_r_net": 1.468,
    "net_inr": 20413.08
   },
   "2024-01": {
    "trades": 3,
    "sum_r_net": 0.303,
    "net_inr": -11567.37
   },
   "2024-02": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2024-03": {
    "trades": 2,
    "sum_r_net": 0.749,
    "net_inr": 15559.42
   },
   "2024-04": {
    "trades": 3,
    "sum_r_net": -1.323,
    "net_inr": -21629.94
   },
   "2024-05": {
    "trades": 3,
    "sum_r_net": -1.24,
    "net_inr": -17698.9
   },
   "2024-06": {
    "trades": 2,
    "sum_r_net": -2.026,
    "net_inr": -40705.08
   },
   "2024-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2024-08": {
    "trades": 3,
    "sum_r_net": -1.202,
    "net_inr": -25797.15
   },
   "2024-09": {
    "trades": 1,
    "sum_r_net": -0.06,
    "net_inr": -1634.94
   },
   "2024-10": {
    "trades": 4,
    "sum_r_net": -1.222,
    "net_inr": -22243.82
   },
   "2024-11": {
    "trades": 1,
    "sum_r_net": -1.017,
    "net_inr": -20090.8
   },
   "2024-12": {
    "trades": 2,
    "sum_r_net": -0.955,
    "net_inr": -23021.93
   },
   "2025-01": {
    "trades": 2,
    "sum_r_net": -1.753,
    "net_inr": -45283.5
   },
   "2025-02": {
    "trades": 2,
    "sum_r_net": 0.106,
    "net_inr": -20668.88
   },
   "2025-03": {
    "trades": 3,
    "sum_r_net": -2.634,
    "net_inr": -154116.55
   },
   "2025-04": {
    "trades": 2,
    "sum_r_net": -2.052,
    "net_inr": -111777.25
   },
   "2025-05": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-06": {
    "trades": 2,
    "sum_r_net": 0.502,
    "net_inr": 41390.51
   },
   "2025-07": {
    "trades": 4,
    "sum_r_net": -0.724,
    "net_inr": -23388.63
   },
   "2025-08": {
    "trades": 1,
    "sum_r_net": -1.064,
    "net_inr": -50769.38
   },
   "2025-09": {
    "trades": 3,
    "sum_r_net": -2.151,
    "net_inr": -102277.63
   },
   "2025-10": {
    "trades": 2,
    "sum_r_net": -2.047,
    "net_inr": -83154.88
   }
  }
 },
 "fill_audit": {
  "clean": true,
  "checked": 126,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 126,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "fut_tsmom@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 112,
  "values_compared": 108695,
  "engine_trades_compared": 1284
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
