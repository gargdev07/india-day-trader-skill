# opt_monthly_condor@1: revision_development stage

Experiment E00262, 2026-11-11. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 128 | yes |
| average net R | > 0.0 | -0.0529 | **no** |
| profit factor (net) | >= 1.1 | 0.733 | **no** |
| fills realistic | every leg filled at its contract's price, by its rule | 0 | yes |
| costs reconcile | legs complete and closed, values, P&L, costs (reference) and max loss reconcile | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 128,
 "win_rate": 0.7188,
 "avg_r": -0.0264,
 "avg_r_net": -0.0529,
 "sum_r_net": -6.77,
 "profit_factor": 0.733,
 "max_drawdown_r": 9.65,
 "net_inr": -49287.52,
 "costs_inr": 26799.08,
 "avg_hold_days": 19.1,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 14,
   "avg_r_net": -0.0921
  },
  "2021": {
   "trades": 24,
   "avg_r_net": -0.046
  },
  "2022": {
   "trades": 24,
   "avg_r_net": -0.1392
  },
  "2023": {
   "trades": 23,
   "avg_r_net": -0.0922
  },
  "2024": {
   "trades": 23,
   "avg_r_net": 0.1133
  },
  "2025": {
   "trades": 20,
   "avg_r_net": -0.076
  }
 },
 "performance": {
  "trades": 128,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.493,
  "sortino": -0.547,
  "recovery_factor": -0.701,
  "worst_trade_r": -1.1561,
  "tail_loss_5pct_r": -1.0792,
  "worst_month_r": -2.211,
  "round_trips_per_year": 24.0,
  "turnover_inr_per_year": 557107.0,
  "cost_to_gross_profit": 0.1314,
  "cost_to_total_gross": null,
  "exposure": 0.7501,
  "avg_open_positions": 1.318,
  "max_consecutive_losses": 4,
  "positive_months": 0.625,
  "monthly": {
   "2020-07": {
    "trades": 2,
    "sum_r_net": 0.428,
    "net_inr": 5332.15
   },
   "2020-08": {
    "trades": 2,
    "sum_r_net": 0.498,
    "net_inr": 6765.02
   },
   "2020-09": {
    "trades": 2,
    "sum_r_net": 0.278,
    "net_inr": 2759.28
   },
   "2020-10": {
    "trades": 2,
    "sum_r_net": -0.071,
    "net_inr": -3216.19
   },
   "2020-11": {
    "trades": 2,
    "sum_r_net": -2.211,
    "net_inr": -25587.91
   },
   "2020-12": {
    "trades": 2,
    "sum_r_net": -0.653,
    "net_inr": -4191.76
   },
   "2021-01": {
    "trades": 2,
    "sum_r_net": 0.44,
    "net_inr": 4148.43
   },
   "2021-02": {
    "trades": 2,
    "sum_r_net": -1.451,
    "net_inr": -19618.94
   },
   "2021-03": {
    "trades": 2,
    "sum_r_net": -0.568,
    "net_inr": -5732.6
   },
   "2021-04": {
    "trades": 2,
    "sum_r_net": 0.754,
    "net_inr": 8007.6
   },
   "2021-05": {
    "trades": 2,
    "sum_r_net": 0.359,
    "net_inr": 4916.42
   },
   "2021-06": {
    "trades": 2,
    "sum_r_net": 0.458,
    "net_inr": 4286.14
   },
   "2021-07": {
    "trades": 2,
    "sum_r_net": 0.303,
    "net_inr": 1866.04
   },
   "2021-08": {
    "trades": 2,
    "sum_r_net": -0.622,
    "net_inr": -3520.53
   },
   "2021-09": {
    "trades": 2,
    "sum_r_net": 0.03,
    "net_inr": 598.39
   },
   "2021-10": {
    "trades": 2,
    "sum_r_net": 0.468,
    "net_inr": 3664.32
   },
   "2021-11": {
    "trades": 2,
    "sum_r_net": 0.265,
    "net_inr": 1993.73
   },
   "2021-12": {
    "trades": 2,
    "sum_r_net": 0.425,
    "net_inr": 2710.09
   },
   "2022-01": {
    "trades": 2,
    "sum_r_net": -1.523,
    "net_inr": -12770.65
   },
   "2022-02": {
    "trades": 2,
    "sum_r_net": 0.208,
    "net_inr": 3040.73
   },
   "2022-03": {
    "trades": 2,
    "sum_r_net": 0.383,
    "net_inr": 5232.29
   },
   "2022-04": {
    "trades": 2,
    "sum_r_net": 0.287,
    "net_inr": 2963.75
   },
   "2022-05": {
    "trades": 2,
    "sum_r_net": -0.674,
    "net_inr": -5769.53
   },
   "2022-06": {
    "trades": 2,
    "sum_r_net": -1.426,
    "net_inr": -11972.66
   },
   "2022-07": {
    "trades": 2,
    "sum_r_net": -0.826,
    "net_inr": -7421.2
   },
   "2022-08": {
    "trades": 2,
    "sum_r_net": -0.472,
    "net_inr": -3019.9
   },
   "2022-09": {
    "trades": 2,
    "sum_r_net": 0.451,
    "net_inr": 3464.12
   },
   "2022-10": {
    "trades": 2,
    "sum_r_net": -1.148,
    "net_inr": -10334.63
   },
   "2022-11": {
    "trades": 2,
    "sum_r_net": 0.494,
    "net_inr": 3445.72
   },
   "2022-12": {
    "trades": 2,
    "sum_r_net": -0.937,
    "net_inr": -4465.39
   },
   "2023-01": {
    "trades": 2,
    "sum_r_net": 0.32,
    "net_inr": 2154.54
   },
   "2023-02": {
    "trades": 2,
    "sum_r_net": 0.545,
    "net_inr": 4203.92
   },
   "2023-03": {
    "trades": 2,
    "sum_r_net": -0.546,
    "net_inr": -2484.24
   },
   "2023-04": {
    "trades": 2,
    "sum_r_net": -0.719,
    "net_inr": -5097.71
   },
   "2023-05": {
    "trades": 2,
    "sum_r_net": 0.488,
    "net_inr": 2685.59
   },
   "2023-06": {
    "trades": 2,
    "sum_r_net": 0.478,
    "net_inr": 2009.48
   },
   "2023-07": {
    "trades": 2,
    "sum_r_net": -0.136,
    "net_inr": -483.55
   },
   "2023-08": {
    "trades": 2,
    "sum_r_net": 0.295,
    "net_inr": 1487.94
   },
   "2023-09": {
    "trades": 2,
    "sum_r_net": -0.431,
    "net_inr": -2620.75
   },
   "2023-10": {
    "trades": 2,
    "sum_r_net": 0.246,
    "net_inr": 1475.77
   },
   "2023-11": {
    "trades": 2,
    "sum_r_net": -0.608,
    "net_inr": -2644.5
   },
   "2023-12": {
    "trades": 2,
    "sum_r_net": -1.947,
    "net_inr": -9533.02
   },
   "2024-01": {
    "trades": 2,
    "sum_r_net": -0.379,
    "net_inr": -3411.72
   },
   "2024-02": {
    "trades": 2,
    "sum_r_net": 0.436,
    "net_inr": 2548.42
   },
   "2024-03": {
    "trades": 2,
    "sum_r_net": 0.432,
    "net_inr": 2691.62
   },
   "2024-04": {
    "trades": 2,
    "sum_r_net": 0.386,
    "net_inr": 1933.0
   },
   "2024-05": {
    "trades": 2,
    "sum_r_net": 0.42,
    "net_inr": 2410.31
   },
   "2024-06": {
    "trades": 2,
    "sum_r_net": 0.354,
    "net_inr": 3266.92
   },
   "2024-07": {
    "trades": 2,
    "sum_r_net": 0.502,
    "net_inr": 3062.19
   },
   "2024-08": {
    "trades": 2,
    "sum_r_net": 0.338,
    "net_inr": 2744.15
   },
   "2024-09": {
    "trades": 2,
    "sum_r_net": 0.371,
    "net_inr": 2620.54
   },
   "2024-10": {
    "trades": 2,
    "sum_r_net": -0.72,
    "net_inr": -4040.98
   },
   "2024-11": {
    "trades": 2,
    "sum_r_net": 0.31,
    "net_inr": 2901.06
   },
   "2024-12": {
    "trades": 2,
    "sum_r_net": 0.369,
    "net_inr": 2567.09
   },
   "2025-01": {
    "trades": 2,
    "sum_r_net": -1.408,
    "net_inr": -11282.87
   },
   "2025-02": {
    "trades": 2,
    "sum_r_net": 0.402,
    "net_inr": 10096.78
   },
   "2025-03": {
    "trades": 2,
    "sum_r_net": 0.459,
    "net_inr": 7559.12
   },
   "2025-04": {
    "trades": 2,
    "sum_r_net": -1.512,
    "net_inr": -28981.13
   },
   "2025-05": {
    "trades": 2,
    "sum_r_net": 0.38,
    "net_inr": 9413.19
   },
   "2025-06": {
    "trades": 2,
    "sum_r_net": 0.374,
    "net_inr": 8396.83
   },
   "2025-07": {
    "trades": 2,
    "sum_r_net": 0.412,
    "net_inr": 8432.28
   },
   "2025-08": {
    "trades": 2,
    "sum_r_net": 0.427,
    "net_inr": 7103.58
   },
   "2025-09": {
    "trades": 2,
    "sum_r_net": 0.542,
    "net_inr": 9273.21
   },
   "2025-10": {
    "trades": 2,
    "sum_r_net": -1.596,
    "net_inr": -27316.91
   }
  }
 },
 "unfilled_attempts": 0,
 "stale_legs": 4,
 "fill_audit": {
  "clean": true,
  "checked": 128,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 128,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "options_liquidity": {
  "orders": 1021,
  "flags": {
   "below the strategy's min_contracts": 7,
   "participation over 1 %": 7
  },
  "shown": [
   {
    "symbol": "BANKNIFTY",
    "contract": "BANKNIFTY-24100-CE-2020-08-27",
    "order": "exit",
    "decision_contracts": 71,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "BANKNIFTY",
    "contract": "BANKNIFTY-32600-CE-2021-02-25",
    "order": "exit",
    "decision_contracts": 24,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "NIFTY",
    "contract": "NIFTY-12250-CE-2020-11-26",
    "order": "exit",
    "decision_contracts": 42,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "NIFTY",
    "contract": "NIFTY-12550-CE-2020-11-26",
    "order": "exit",
    "decision_contracts": 25,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "NIFTY",
    "contract": "NIFTY-11100-PE-2020-11-26",
    "order": "exit",
    "decision_contracts": 86,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "NIFTY",
    "contract": "NIFTY-16050-CE-2021-05-27",
    "order": "exit",
    "decision_contracts": 94,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "NIFTY",
    "contract": "NIFTY-15950-PE-2022-06-30",
    "order": "exit",
    "decision_contracts": 19,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   }
  ],
  "spreads": "not measurable: no bid/ask history",
  "depth": "not measurable: no order-book history",
  "measured_on": "the session before each order"
 },
 "look_ahead_audit": {
  "strategy": "opt_monthly_condor@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 40,
  "values_compared": 40,
  "engine_trades_compared": 1310
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
