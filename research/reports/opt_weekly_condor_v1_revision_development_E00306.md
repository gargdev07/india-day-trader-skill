# opt_weekly_condor@1: revision_development stage

Experiment E00306, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 518 | yes |
| average net R | > 0.0 | -0.0805 | **no** |
| profit factor (net) | >= 1.1 | 0.619 | **no** |
| fills realistic | every leg filled at its contract's price, by its rule | 0 | yes |
| costs reconcile | legs complete and closed, values, P&L, costs (reference) and max loss reconcile | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 518,
 "win_rate": 0.5405,
 "avg_r": -0.0241,
 "avg_r_net": -0.0805,
 "sum_r_net": -41.67,
 "profit_factor": 0.619,
 "max_drawdown_r": 42.71,
 "net_inr": -157517.0,
 "costs_inr": 102991.61,
 "avg_hold_days": 4.7,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 54,
   "avg_r_net": -0.1677
  },
  "2021": {
   "trades": 104,
   "avg_r_net": -0.0121
  },
  "2022": {
   "trades": 104,
   "avg_r_net": -0.0417
  },
  "2023": {
   "trades": 104,
   "avg_r_net": -0.1102
  },
  "2024": {
   "trades": 99,
   "avg_r_net": -0.1262
  },
  "2025": {
   "trades": 53,
   "avg_r_net": -0.0577
  }
 },
 "performance": {
  "trades": 518,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -1.593,
  "sortino": -1.666,
  "recovery_factor": -0.976,
  "worst_trade_r": -1.2107,
  "tail_loss_5pct_r": -1.1184,
  "worst_month_r": -3.376,
  "round_trips_per_year": 97.1,
  "turnover_inr_per_year": 1073965.0,
  "cost_to_gross_profit": 0.2911,
  "cost_to_total_gross": null,
  "exposure": 0.8507,
  "avg_open_positions": 1.527,
  "max_consecutive_losses": 7,
  "positive_months": 0.3125,
  "monthly": {
   "2020-07": {
    "trades": 8,
    "sum_r_net": -1.473,
    "net_inr": -10069.31
   },
   "2020-08": {
    "trades": 8,
    "sum_r_net": 0.248,
    "net_inr": 901.83
   },
   "2020-09": {
    "trades": 10,
    "sum_r_net": -2.288,
    "net_inr": -11628.14
   },
   "2020-10": {
    "trades": 8,
    "sum_r_net": -1.73,
    "net_inr": -10979.7
   },
   "2020-11": {
    "trades": 8,
    "sum_r_net": -3.227,
    "net_inr": -19157.7
   },
   "2020-12": {
    "trades": 10,
    "sum_r_net": -0.805,
    "net_inr": -2135.98
   },
   "2021-01": {
    "trades": 8,
    "sum_r_net": -1.736,
    "net_inr": -5656.3
   },
   "2021-02": {
    "trades": 8,
    "sum_r_net": -0.501,
    "net_inr": -8457.48
   },
   "2021-03": {
    "trades": 10,
    "sum_r_net": 3.067,
    "net_inr": 13667.81
   },
   "2021-04": {
    "trades": 8,
    "sum_r_net": 0.721,
    "net_inr": 2107.21
   },
   "2021-05": {
    "trades": 8,
    "sum_r_net": -1.375,
    "net_inr": -6903.35
   },
   "2021-06": {
    "trades": 10,
    "sum_r_net": 2.734,
    "net_inr": 8360.55
   },
   "2021-07": {
    "trades": 8,
    "sum_r_net": -0.79,
    "net_inr": -3396.88
   },
   "2021-08": {
    "trades": 8,
    "sum_r_net": -1.814,
    "net_inr": -4002.26
   },
   "2021-09": {
    "trades": 10,
    "sum_r_net": 1.224,
    "net_inr": 1507.15
   },
   "2021-10": {
    "trades": 8,
    "sum_r_net": 0.146,
    "net_inr": 529.77
   },
   "2021-11": {
    "trades": 8,
    "sum_r_net": -0.723,
    "net_inr": -1769.36
   },
   "2021-12": {
    "trades": 10,
    "sum_r_net": 0.246,
    "net_inr": 1946.98
   },
   "2022-01": {
    "trades": 8,
    "sum_r_net": -3.376,
    "net_inr": -14004.35
   },
   "2022-02": {
    "trades": 8,
    "sum_r_net": 0.925,
    "net_inr": 4422.6
   },
   "2022-03": {
    "trades": 10,
    "sum_r_net": 2.998,
    "net_inr": 16502.8
   },
   "2022-04": {
    "trades": 8,
    "sum_r_net": -0.372,
    "net_inr": -1299.41
   },
   "2022-05": {
    "trades": 8,
    "sum_r_net": -0.681,
    "net_inr": -3149.39
   },
   "2022-06": {
    "trades": 10,
    "sum_r_net": -0.296,
    "net_inr": 993.81
   },
   "2022-07": {
    "trades": 8,
    "sum_r_net": -1.178,
    "net_inr": -4747.48
   },
   "2022-08": {
    "trades": 8,
    "sum_r_net": -1.258,
    "net_inr": -2597.11
   },
   "2022-09": {
    "trades": 10,
    "sum_r_net": -1.509,
    "net_inr": -5346.06
   },
   "2022-10": {
    "trades": 8,
    "sum_r_net": -2.364,
    "net_inr": -12016.25
   },
   "2022-11": {
    "trades": 10,
    "sum_r_net": 0.456,
    "net_inr": 1800.7
   },
   "2022-12": {
    "trades": 8,
    "sum_r_net": -0.362,
    "net_inr": -613.28
   },
   "2023-01": {
    "trades": 8,
    "sum_r_net": 1.381,
    "net_inr": 4041.68
   },
   "2023-02": {
    "trades": 8,
    "sum_r_net": -0.956,
    "net_inr": -166.49
   },
   "2023-03": {
    "trades": 10,
    "sum_r_net": -3.141,
    "net_inr": -7004.48
   },
   "2023-04": {
    "trades": 8,
    "sum_r_net": -1.582,
    "net_inr": -3125.81
   },
   "2023-05": {
    "trades": 10,
    "sum_r_net": 1.342,
    "net_inr": 2375.05
   },
   "2023-06": {
    "trades": 8,
    "sum_r_net": 1.261,
    "net_inr": 2721.14
   },
   "2023-07": {
    "trades": 8,
    "sum_r_net": -2.053,
    "net_inr": -4926.56
   },
   "2023-08": {
    "trades": 10,
    "sum_r_net": -0.26,
    "net_inr": -1362.49
   },
   "2023-09": {
    "trades": 8,
    "sum_r_net": -1.387,
    "net_inr": -2874.08
   },
   "2023-10": {
    "trades": 9,
    "sum_r_net": -1.409,
    "net_inr": -2311.75
   },
   "2023-11": {
    "trades": 9,
    "sum_r_net": -2.271,
    "net_inr": -4152.87
   },
   "2023-12": {
    "trades": 8,
    "sum_r_net": -1.918,
    "net_inr": -4563.97
   },
   "2024-01": {
    "trades": 10,
    "sum_r_net": 0.577,
    "net_inr": 2373.63
   },
   "2024-02": {
    "trades": 8,
    "sum_r_net": 0.433,
    "net_inr": 1547.04
   },
   "2024-03": {
    "trades": 8,
    "sum_r_net": -1.403,
    "net_inr": -5263.21
   },
   "2024-04": {
    "trades": 9,
    "sum_r_net": -2.785,
    "net_inr": -8483.35
   },
   "2024-05": {
    "trades": 9,
    "sum_r_net": -0.716,
    "net_inr": -2059.26
   },
   "2024-06": {
    "trades": 8,
    "sum_r_net": -0.254,
    "net_inr": 164.89
   },
   "2024-07": {
    "trades": 10,
    "sum_r_net": -0.415,
    "net_inr": -876.78
   },
   "2024-08": {
    "trades": 8,
    "sum_r_net": -1.559,
    "net_inr": -6274.59
   },
   "2024-09": {
    "trades": 9,
    "sum_r_net": -1.689,
    "net_inr": -8166.53
   },
   "2024-10": {
    "trades": 9,
    "sum_r_net": -1.881,
    "net_inr": -6367.53
   },
   "2024-11": {
    "trades": 7,
    "sum_r_net": -2.399,
    "net_inr": -9462.38
   },
   "2024-12": {
    "trades": 5,
    "sum_r_net": -0.707,
    "net_inr": -4175.34
   },
   "2025-01": {
    "trades": 6,
    "sum_r_net": 0.268,
    "net_inr": 3175.08
   },
   "2025-02": {
    "trades": 5,
    "sum_r_net": 0.164,
    "net_inr": 4744.86
   },
   "2025-03": {
    "trades": 5,
    "sum_r_net": -1.279,
    "net_inr": -8768.77
   },
   "2025-04": {
    "trades": 6,
    "sum_r_net": -0.925,
    "net_inr": -6796.33
   },
   "2025-05": {
    "trades": 5,
    "sum_r_net": 0.703,
    "net_inr": 7253.06
   },
   "2025-06": {
    "trades": 5,
    "sum_r_net": 0.763,
    "net_inr": 6450.52
   },
   "2025-07": {
    "trades": 6,
    "sum_r_net": 0.347,
    "net_inr": 4906.29
   },
   "2025-08": {
    "trades": 5,
    "sum_r_net": -2.075,
    "net_inr": -15907.59
   },
   "2025-09": {
    "trades": 6,
    "sum_r_net": -0.749,
    "net_inr": -7318.4
   },
   "2025-10": {
    "trades": 5,
    "sum_r_net": -0.01,
    "net_inr": -1673.1
   }
  }
 },
 "unfilled_attempts": 1,
 "stale_legs": 0,
 "fill_audit": {
  "clean": true,
  "checked": 518,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 518,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "options_liquidity": {
  "orders": 4144,
  "flags": {},
  "shown": [],
  "spreads": "not measurable: no bid/ask history",
  "depth": "not measurable: no order-book history",
  "measured_on": "the session before each order"
 },
 "look_ahead_audit": {
  "strategy": "opt_weekly_condor@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 40,
  "values_compared": 40,
  "engine_trades_compared": 5650
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
