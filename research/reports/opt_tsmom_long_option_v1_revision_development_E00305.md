# opt_tsmom_long_option@1: revision_development stage

Experiment E00305, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 128 | yes |
| average net R | > 0.0 | -0.28 | **no** |
| profit factor (net) | >= 1.1 | 0.514 | **no** |
| fills realistic | every leg filled at its contract's price, by its rule | 0 | yes |
| costs reconcile | legs complete and closed, values, P&L, costs (reference) and max loss reconcile | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 128,
 "win_rate": 0.2734,
 "avg_r": -0.2741,
 "avg_r_net": -0.28,
 "sum_r_net": -35.85,
 "profit_factor": 0.514,
 "max_drawdown_r": 35.85,
 "net_inr": -621978.02,
 "costs_inr": 8303.84,
 "avg_hold_days": 19.7,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 14,
   "avg_r_net": -0.4372
  },
  "2021": {
   "trades": 24,
   "avg_r_net": -0.0105
  },
  "2022": {
   "trades": 24,
   "avg_r_net": -0.4397
  },
  "2023": {
   "trades": 23,
   "avg_r_net": -0.0026
  },
  "2024": {
   "trades": 23,
   "avg_r_net": -0.3883
  },
  "2025": {
   "trades": 20,
   "avg_r_net": -0.4964
  }
 },
 "performance": {
  "trades": 128,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -1.354,
  "sortino": -1.555,
  "recovery_factor": -1.0,
  "worst_trade_r": -0.9989,
  "tail_loss_5pct_r": -0.9973,
  "worst_month_r": -1.994,
  "round_trips_per_year": 24.0,
  "turnover_inr_per_year": 512045.0,
  "cost_to_gross_profit": 0.0204,
  "cost_to_total_gross": null,
  "exposure": 0.6942,
  "avg_open_positions": 1.357,
  "max_consecutive_losses": 9,
  "positive_months": 0.3281,
  "monthly": {
   "2020-07": {
    "trades": 2,
    "sum_r_net": -1.488,
    "net_inr": -21058.83
   },
   "2020-08": {
    "trades": 2,
    "sum_r_net": -1.626,
    "net_inr": -28832.21
   },
   "2020-09": {
    "trades": 2,
    "sum_r_net": 0.291,
    "net_inr": 9874.22
   },
   "2020-10": {
    "trades": 2,
    "sum_r_net": -1.877,
    "net_inr": -23544.97
   },
   "2020-11": {
    "trades": 2,
    "sum_r_net": -1.992,
    "net_inr": -35373.06
   },
   "2020-12": {
    "trades": 2,
    "sum_r_net": 0.492,
    "net_inr": -496.99
   },
   "2021-01": {
    "trades": 2,
    "sum_r_net": 0.08,
    "net_inr": -3815.09
   },
   "2021-02": {
    "trades": 2,
    "sum_r_net": 1.102,
    "net_inr": 14592.21
   },
   "2021-03": {
    "trades": 2,
    "sum_r_net": -1.866,
    "net_inr": -17113.73
   },
   "2021-04": {
    "trades": 2,
    "sum_r_net": -1.904,
    "net_inr": -19436.09
   },
   "2021-05": {
    "trades": 2,
    "sum_r_net": -1.261,
    "net_inr": -16135.88
   },
   "2021-06": {
    "trades": 2,
    "sum_r_net": -0.752,
    "net_inr": -13904.86
   },
   "2021-07": {
    "trades": 2,
    "sum_r_net": -0.916,
    "net_inr": -8505.22
   },
   "2021-08": {
    "trades": 2,
    "sum_r_net": 1.795,
    "net_inr": 9963.26
   },
   "2021-09": {
    "trades": 2,
    "sum_r_net": 1.764,
    "net_inr": 13680.33
   },
   "2021-10": {
    "trades": 2,
    "sum_r_net": 3.779,
    "net_inr": 35997.5
   },
   "2021-11": {
    "trades": 2,
    "sum_r_net": -1.784,
    "net_inr": -17830.89
   },
   "2021-12": {
    "trades": 2,
    "sum_r_net": -1.889,
    "net_inr": -18673.58
   },
   "2022-01": {
    "trades": 2,
    "sum_r_net": 1.682,
    "net_inr": 23215.19
   },
   "2022-02": {
    "trades": 2,
    "sum_r_net": -1.179,
    "net_inr": -20194.89
   },
   "2022-03": {
    "trades": 2,
    "sum_r_net": 0.144,
    "net_inr": -5578.74
   },
   "2022-04": {
    "trades": 2,
    "sum_r_net": -1.08,
    "net_inr": -11890.92
   },
   "2022-05": {
    "trades": 2,
    "sum_r_net": -1.994,
    "net_inr": -23599.47
   },
   "2022-06": {
    "trades": 2,
    "sum_r_net": 0.925,
    "net_inr": 7417.48
   },
   "2022-07": {
    "trades": 2,
    "sum_r_net": -1.983,
    "net_inr": -28491.11
   },
   "2022-08": {
    "trades": 2,
    "sum_r_net": 1.738,
    "net_inr": 21106.03
   },
   "2022-09": {
    "trades": 2,
    "sum_r_net": 0.087,
    "net_inr": 1458.82
   },
   "2022-10": {
    "trades": 2,
    "sum_r_net": -1.963,
    "net_inr": -28017.23
   },
   "2022-11": {
    "trades": 2,
    "sum_r_net": -1.909,
    "net_inr": -19377.54
   },
   "2022-12": {
    "trades": 2,
    "sum_r_net": -1.923,
    "net_inr": -12985.97
   },
   "2023-01": {
    "trades": 2,
    "sum_r_net": -1.415,
    "net_inr": -11361.16
   },
   "2023-02": {
    "trades": 2,
    "sum_r_net": -0.8,
    "net_inr": -7615.11
   },
   "2023-03": {
    "trades": 2,
    "sum_r_net": -1.722,
    "net_inr": -11885.68
   },
   "2023-04": {
    "trades": 2,
    "sum_r_net": 0.292,
    "net_inr": 5140.04
   },
   "2023-05": {
    "trades": 2,
    "sum_r_net": -0.405,
    "net_inr": -1167.71
   },
   "2023-06": {
    "trades": 2,
    "sum_r_net": -0.508,
    "net_inr": -4376.67
   },
   "2023-07": {
    "trades": 2,
    "sum_r_net": 3.148,
    "net_inr": 21089.96
   },
   "2023-08": {
    "trades": 2,
    "sum_r_net": -1.359,
    "net_inr": -8941.36
   },
   "2023-09": {
    "trades": 2,
    "sum_r_net": 0.779,
    "net_inr": 4781.19
   },
   "2023-10": {
    "trades": 2,
    "sum_r_net": -1.585,
    "net_inr": -12313.29
   },
   "2023-11": {
    "trades": 2,
    "sum_r_net": 0.542,
    "net_inr": 4624.01
   },
   "2023-12": {
    "trades": 2,
    "sum_r_net": 2.462,
    "net_inr": 13828.77
   },
   "2024-01": {
    "trades": 2,
    "sum_r_net": -1.877,
    "net_inr": -16291.88
   },
   "2024-02": {
    "trades": 2,
    "sum_r_net": -0.004,
    "net_inr": -365.61
   },
   "2024-03": {
    "trades": 2,
    "sum_r_net": -1.313,
    "net_inr": -11550.46
   },
   "2024-04": {
    "trades": 2,
    "sum_r_net": -1.312,
    "net_inr": -9685.28
   },
   "2024-05": {
    "trades": 2,
    "sum_r_net": -1.048,
    "net_inr": -9239.78
   },
   "2024-06": {
    "trades": 2,
    "sum_r_net": 1.287,
    "net_inr": 18569.79
   },
   "2024-07": {
    "trades": 2,
    "sum_r_net": -0.081,
    "net_inr": -2095.97
   },
   "2024-08": {
    "trades": 2,
    "sum_r_net": -1.72,
    "net_inr": -18185.56
   },
   "2024-09": {
    "trades": 2,
    "sum_r_net": 0.802,
    "net_inr": 9159.5
   },
   "2024-10": {
    "trades": 2,
    "sum_r_net": -1.897,
    "net_inr": -18114.27
   },
   "2024-11": {
    "trades": 2,
    "sum_r_net": -1.97,
    "net_inr": -23061.49
   },
   "2024-12": {
    "trades": 2,
    "sum_r_net": -0.702,
    "net_inr": -7328.32
   },
   "2025-01": {
    "trades": 2,
    "sum_r_net": 1.069,
    "net_inr": 17166.1
   },
   "2025-02": {
    "trades": 2,
    "sum_r_net": -1.718,
    "net_inr": -61962.97
   },
   "2025-03": {
    "trades": 2,
    "sum_r_net": -1.883,
    "net_inr": -52141.18
   },
   "2025-04": {
    "trades": 2,
    "sum_r_net": 0.666,
    "net_inr": 20013.01
   },
   "2025-05": {
    "trades": 2,
    "sum_r_net": -0.871,
    "net_inr": -28495.19
   },
   "2025-06": {
    "trades": 2,
    "sum_r_net": -1.357,
    "net_inr": -40437.86
   },
   "2025-07": {
    "trades": 2,
    "sum_r_net": -0.322,
    "net_inr": -10257.84
   },
   "2025-08": {
    "trades": 2,
    "sum_r_net": -1.622,
    "net_inr": -36674.35
   },
   "2025-09": {
    "trades": 2,
    "sum_r_net": -1.925,
    "net_inr": -48911.27
   },
   "2025-10": {
    "trades": 2,
    "sum_r_net": -1.966,
    "net_inr": -46337.9
   }
  }
 },
 "unfilled_attempts": 0,
 "stale_legs": 2,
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
  "orders": 256,
  "flags": {
   "below the strategy's min_contracts": 8,
   "participation over 1 %": 8,
   "decision session had no trades": 1,
   "more lots than the decision session traded": 1
  },
  "shown": [
   {
    "symbol": "BANKNIFTY",
    "contract": "BANKNIFTY-23600-PE-2020-09-24",
    "order": "exit",
    "decision_contracts": 9,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "BANKNIFTY",
    "contract": "BANKNIFTY-30400-PE-2021-02-25",
    "order": "exit",
    "decision_contracts": 1,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "BANKNIFTY",
    "contract": "BANKNIFTY-37600-CE-2021-10-28",
    "order": "exit",
    "decision_contracts": 33,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "BANKNIFTY",
    "contract": "BANKNIFTY-35200-CE-2022-01-27",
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
    "contract": "BANKNIFTY-37400-CE-2022-08-25",
    "order": "exit",
    "decision_contracts": 29,
    "lots": 1,
    "flags": [
     "below the strategy's min_contracts",
     "participation over 1 %"
    ]
   },
   {
    "symbol": "NIFTY",
    "contract": "NIFTY-13850-CE-2021-02-25",
    "order": "exit",
    "decision_contracts": 0,
    "lots": 1,
    "flags": [
     "decision session had no trades",
     "more lots than the decision session traded"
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
    "contract": "NIFTY-16950-CE-2022-08-25",
    "order": "exit",
    "decision_contracts": 21,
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
  "strategy": "opt_tsmom_long_option@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 40,
  "values_compared": 36915,
  "engine_trades_compared": 1310
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
