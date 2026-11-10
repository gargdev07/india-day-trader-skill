# opt_straddle_low_iv@1: revision_development stage

Experiment E00263, 2026-11-11. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 55 | **no** |
| average net R | > 0.0 | -0.0685 | **no** |
| profit factor (net) | >= 1.1 | 0.653 | **no** |
| fills realistic | every leg filled at its contract's price, by its rule | 0 | yes |
| costs reconcile | legs complete and closed, values, P&L, costs (reference) and max loss reconcile | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 55,
 "win_rate": 0.4182,
 "avg_r": -0.0624,
 "avg_r_net": -0.0685,
 "sum_r_net": -3.77,
 "profit_factor": 0.653,
 "max_drawdown_r": 5.22,
 "net_inr": -153572.47,
 "costs_inr": 7636.19,
 "avg_hold_days": 18.1,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 4,
   "avg_r_net": 0.2147
  },
  "2021": {
   "trades": 11,
   "avg_r_net": -0.0496
  },
  "2022": {
   "trades": 14,
   "avg_r_net": -0.0821
  },
  "2023": {
   "trades": 6,
   "avg_r_net": 0.0204
  },
  "2024": {
   "trades": 14,
   "avg_r_net": -0.0745
  },
  "2025": {
   "trades": 6,
   "avg_r_net": -0.3351
  }
 },
 "performance": {
  "trades": 55,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.498,
  "sortino": -0.629,
  "recovery_factor": -0.722,
  "worst_trade_r": -0.5997,
  "tail_loss_5pct_r": -0.5937,
  "worst_month_r": -1.153,
  "round_trips_per_year": 10.3,
  "turnover_inr_per_year": 516870.0,
  "cost_to_gross_profit": 0.0399,
  "cost_to_total_gross": null,
  "exposure": 0.3438,
  "avg_open_positions": 0.538,
  "max_consecutive_losses": 6,
  "positive_months": 0.2344,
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
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-10": {
    "trades": 2,
    "sum_r_net": 0.615,
    "net_inr": 18857.35
   },
   "2020-11": {
    "trades": 1,
    "sum_r_net": 0.837,
    "net_inr": 26615.27
   },
   "2020-12": {
    "trades": 1,
    "sum_r_net": -0.593,
    "net_inr": -17304.06
   },
   "2021-01": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2021-02": {
    "trades": 2,
    "sum_r_net": 0.179,
    "net_inr": 5840.76
   },
   "2021-03": {
    "trades": 2,
    "sum_r_net": -0.22,
    "net_inr": -5643.05
   },
   "2021-04": {
    "trades": 1,
    "sum_r_net": 0.078,
    "net_inr": 1520.44
   },
   "2021-05": {
    "trades": 1,
    "sum_r_net": -0.6,
    "net_inr": -22641.49
   },
   "2021-06": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2021-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2021-08": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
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
    "trades": 1,
    "sum_r_net": 0.223,
    "net_inr": 4535.79
   },
   "2021-12": {
    "trades": 2,
    "sum_r_net": 0.05,
    "net_inr": 1654.63
   },
   "2022-01": {
    "trades": 2,
    "sum_r_net": -0.256,
    "net_inr": -4079.79
   },
   "2022-02": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-03": {
    "trades": 2,
    "sum_r_net": -0.661,
    "net_inr": -23724.56
   },
   "2022-04": {
    "trades": 2,
    "sum_r_net": -1.153,
    "net_inr": -28683.07
   },
   "2022-05": {
    "trades": 2,
    "sum_r_net": 1.185,
    "net_inr": 27922.23
   },
   "2022-06": {
    "trades": 2,
    "sum_r_net": 0.759,
    "net_inr": 16592.58
   },
   "2022-07": {
    "trades": 2,
    "sum_r_net": -0.178,
    "net_inr": -3254.84
   },
   "2022-08": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-09": {
    "trades": 1,
    "sum_r_net": -0.335,
    "net_inr": -6687.29
   },
   "2022-10": {
    "trades": 1,
    "sum_r_net": -0.349,
    "net_inr": -7812.18
   },
   "2022-11": {
    "trades": 2,
    "sum_r_net": -0.417,
    "net_inr": -8855.79
   },
   "2022-12": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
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
    "trades": 1,
    "sum_r_net": 0.231,
    "net_inr": 2602.06
   },
   "2023-04": {
    "trades": 2,
    "sum_r_net": -0.268,
    "net_inr": -2825.99
   },
   "2023-05": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-06": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-08": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-09": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-10": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-11": {
    "trades": 2,
    "sum_r_net": -0.037,
    "net_inr": -1553.0
   },
   "2023-12": {
    "trades": 1,
    "sum_r_net": 0.197,
    "net_inr": 2741.95
   },
   "2024-01": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2024-02": {
    "trades": 2,
    "sum_r_net": -0.59,
    "net_inr": -10408.06
   },
   "2024-03": {
    "trades": 1,
    "sum_r_net": -0.014,
    "net_inr": -233.26
   },
   "2024-04": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2024-05": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2024-06": {
    "trades": 2,
    "sum_r_net": 0.752,
    "net_inr": 23178.95
   },
   "2024-07": {
    "trades": 2,
    "sum_r_net": 0.003,
    "net_inr": -92.05
   },
   "2024-08": {
    "trades": 1,
    "sum_r_net": -0.225,
    "net_inr": -3799.16
   },
   "2024-09": {
    "trades": 1,
    "sum_r_net": -0.445,
    "net_inr": -7747.27
   },
   "2024-10": {
    "trades": 2,
    "sum_r_net": 0.27,
    "net_inr": 2817.52
   },
   "2024-11": {
    "trades": 1,
    "sum_r_net": 0.058,
    "net_inr": 1628.54
   },
   "2024-12": {
    "trades": 2,
    "sum_r_net": -0.852,
    "net_inr": -19122.86
   },
   "2025-01": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-02": {
    "trades": 1,
    "sum_r_net": -0.338,
    "net_inr": -16533.65
   },
   "2025-03": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-04": {
    "trades": 1,
    "sum_r_net": 0.42,
    "net_inr": 30332.65
   },
   "2025-05": {
    "trades": 2,
    "sum_r_net": -1.024,
    "net_inr": -65465.79
   },
   "2025-06": {
    "trades": 2,
    "sum_r_net": -1.07,
    "net_inr": -63945.98
   },
   "2025-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-08": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-09": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-10": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   }
  }
 },
 "unfilled_attempts": 0,
 "stale_legs": 0,
 "fill_audit": {
  "clean": true,
  "checked": 55,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 55,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "options_liquidity": {
  "orders": 220,
  "flags": {
   "below the strategy's min_contracts": 15,
   "participation over 1 %": 15
  },
  "shown": [
   {
    "symbol": "BANKNIFTY",
    "contract": "BANKNIFTY-22300-CE-2020-10-29",
    "order": "exit",
    "decision_contracts": 7,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "BANKNIFTY",
    "contract": "BANKNIFTY-26300-CE-2020-11-26",
    "order": "exit",
    "decision_contracts": 24,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "BANKNIFTY",
    "contract": "BANKNIFTY-33300-CE-2021-02-25",
    "order": "exit",
    "decision_contracts": 2,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "BANKNIFTY",
    "contract": "BANKNIFTY-36700-PE-2021-03-25",
    "order": "exit",
    "decision_contracts": 6,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "BANKNIFTY",
    "contract": "BANKNIFTY-36700-PE-2021-12-30",
    "order": "exit",
    "decision_contracts": 69,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "BANKNIFTY",
    "contract": "BANKNIFTY-35600-CE-2022-01-27",
    "order": "exit",
    "decision_contracts": 54,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "BANKNIFTY",
    "contract": "BANKNIFTY-35700-PE-2022-06-30",
    "order": "exit",
    "decision_contracts": 3,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "BANKNIFTY",
    "contract": "BANKNIFTY-47200-CE-2024-06-26",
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
    "contract": "NIFTY-11450-CE-2020-10-29",
    "order": "exit",
    "decision_contracts": 53,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "NIFTY",
    "contract": "NIFTY-14350-CE-2021-02-25",
    "order": "exit",
    "decision_contracts": 22,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "NIFTY",
    "contract": "NIFTY-14950-PE-2021-04-29",
    "order": "exit",
    "decision_contracts": 35,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "NIFTY",
    "contract": "NIFTY-17450-PE-2021-12-30",
    "order": "exit",
    "decision_contracts": 95,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "NIFTY",
    "contract": "NIFTY-17250-CE-2022-01-27",
    "order": "exit",
    "decision_contracts": 66,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "NIFTY",
    "contract": "NIFTY-17250-PE-2022-05-26",
    "order": "exit",
    "decision_contracts": 31,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "NIFTY",
    "contract": "NIFTY-21900-CE-2024-06-27",
    "order": "exit",
    "decision_contracts": 71,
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
  "strategy": "opt_straddle_low_iv@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 40,
  "values_compared": 36512,
  "engine_trades_compared": 566
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
