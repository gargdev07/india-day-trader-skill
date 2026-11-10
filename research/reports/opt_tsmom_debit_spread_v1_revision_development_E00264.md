# opt_tsmom_debit_spread@1: revision_development stage

Experiment E00264, 2026-11-11. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 128 | yes |
| average net R | > 0.0 | -0.2852 | **no** |
| profit factor (net) | >= 1.1 | 0.478 | **no** |
| fills realistic | every leg filled at its contract's price, by its rule | 0 | yes |
| costs reconcile | legs complete and closed, values, P&L, costs (reference) and max loss reconcile | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 128,
 "win_rate": 0.2812,
 "avg_r": -0.2699,
 "avg_r_net": -0.2852,
 "sum_r_net": -36.51,
 "profit_factor": 0.478,
 "max_drawdown_r": 36.51,
 "net_inr": -415158.18,
 "costs_inr": 15095.39,
 "avg_hold_days": 19.7,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 14,
   "avg_r_net": -0.3882
  },
  "2021": {
   "trades": 24,
   "avg_r_net": -0.026
  },
  "2022": {
   "trades": 24,
   "avg_r_net": -0.483
  },
  "2023": {
   "trades": 23,
   "avg_r_net": -0.0899
  },
  "2024": {
   "trades": 23,
   "avg_r_net": -0.3049
  },
  "2025": {
   "trades": 20,
   "avg_r_net": -0.4888
  }
 },
 "performance": {
  "trades": 128,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -1.482,
  "sortino": -1.645,
  "recovery_factor": -1.0,
  "worst_trade_r": -1.0148,
  "tail_loss_5pct_r": -1.0105,
  "worst_month_r": -2.016,
  "round_trips_per_year": 24.0,
  "turnover_inr_per_year": 654861.0,
  "cost_to_gross_profit": 0.0569,
  "cost_to_total_gross": null,
  "exposure": 0.6993,
  "avg_open_positions": 1.362,
  "max_consecutive_losses": 9,
  "positive_months": 0.3438,
  "monthly": {
   "2020-07": {
    "trades": 2,
    "sum_r_net": -1.368,
    "net_inr": -11967.94
   },
   "2020-08": {
    "trades": 2,
    "sum_r_net": -1.504,
    "net_inr": -17494.75
   },
   "2020-09": {
    "trades": 2,
    "sum_r_net": 0.85,
    "net_inr": 12381.11
   },
   "2020-10": {
    "trades": 2,
    "sum_r_net": -1.884,
    "net_inr": -15878.83
   },
   "2020-11": {
    "trades": 2,
    "sum_r_net": -2.013,
    "net_inr": -24163.09
   },
   "2020-12": {
    "trades": 2,
    "sum_r_net": 0.353,
    "net_inr": -725.76
   },
   "2021-01": {
    "trades": 2,
    "sum_r_net": 0.131,
    "net_inr": -1494.97
   },
   "2021-02": {
    "trades": 2,
    "sum_r_net": 0.964,
    "net_inr": 9519.54
   },
   "2021-03": {
    "trades": 2,
    "sum_r_net": -1.889,
    "net_inr": -13555.66
   },
   "2021-04": {
    "trades": 2,
    "sum_r_net": -1.892,
    "net_inr": -12262.33
   },
   "2021-05": {
    "trades": 2,
    "sum_r_net": -1.083,
    "net_inr": -10633.71
   },
   "2021-06": {
    "trades": 2,
    "sum_r_net": -0.442,
    "net_inr": -7083.03
   },
   "2021-07": {
    "trades": 2,
    "sum_r_net": -0.707,
    "net_inr": -5011.89
   },
   "2021-08": {
    "trades": 2,
    "sum_r_net": 1.062,
    "net_inr": 4331.1
   },
   "2021-09": {
    "trades": 2,
    "sum_r_net": 1.596,
    "net_inr": 9501.82
   },
   "2021-10": {
    "trades": 2,
    "sum_r_net": 4.615,
    "net_inr": 26737.33
   },
   "2021-11": {
    "trades": 2,
    "sum_r_net": -1.733,
    "net_inr": -12182.5
   },
   "2021-12": {
    "trades": 2,
    "sum_r_net": -1.896,
    "net_inr": -13840.47
   },
   "2022-01": {
    "trades": 2,
    "sum_r_net": 0.782,
    "net_inr": 8492.36
   },
   "2022-02": {
    "trades": 2,
    "sum_r_net": -0.921,
    "net_inr": -11718.92
   },
   "2022-03": {
    "trades": 2,
    "sum_r_net": 0.549,
    "net_inr": 3255.58
   },
   "2022-04": {
    "trades": 2,
    "sum_r_net": -0.796,
    "net_inr": -7141.28
   },
   "2022-05": {
    "trades": 2,
    "sum_r_net": -2.016,
    "net_inr": -18796.98
   },
   "2022-06": {
    "trades": 2,
    "sum_r_net": 0.283,
    "net_inr": -927.05
   },
   "2022-07": {
    "trades": 2,
    "sum_r_net": -1.998,
    "net_inr": -18610.15
   },
   "2022-08": {
    "trades": 2,
    "sum_r_net": 0.012,
    "net_inr": 74.53
   },
   "2022-09": {
    "trades": 2,
    "sum_r_net": 0.417,
    "net_inr": 3212.59
   },
   "2022-10": {
    "trades": 2,
    "sum_r_net": -1.975,
    "net_inr": -18340.63
   },
   "2022-11": {
    "trades": 2,
    "sum_r_net": -1.905,
    "net_inr": -12746.02
   },
   "2022-12": {
    "trades": 2,
    "sum_r_net": -1.951,
    "net_inr": -9642.79
   },
   "2023-01": {
    "trades": 2,
    "sum_r_net": -1.293,
    "net_inr": -7918.86
   },
   "2023-02": {
    "trades": 2,
    "sum_r_net": -0.593,
    "net_inr": -1351.71
   },
   "2023-03": {
    "trades": 2,
    "sum_r_net": -1.695,
    "net_inr": -8672.71
   },
   "2023-04": {
    "trades": 2,
    "sum_r_net": 0.277,
    "net_inr": 4470.12
   },
   "2023-05": {
    "trades": 2,
    "sum_r_net": -0.035,
    "net_inr": 1203.28
   },
   "2023-06": {
    "trades": 2,
    "sum_r_net": -0.224,
    "net_inr": -1609.76
   },
   "2023-07": {
    "trades": 2,
    "sum_r_net": 2.089,
    "net_inr": 10605.54
   },
   "2023-08": {
    "trades": 2,
    "sum_r_net": -1.165,
    "net_inr": -5371.34
   },
   "2023-09": {
    "trades": 2,
    "sum_r_net": 1.042,
    "net_inr": 4929.87
   },
   "2023-10": {
    "trades": 2,
    "sum_r_net": -1.487,
    "net_inr": -8496.06
   },
   "2023-11": {
    "trades": 2,
    "sum_r_net": 0.194,
    "net_inr": 1736.71
   },
   "2023-12": {
    "trades": 2,
    "sum_r_net": 0.423,
    "net_inr": 1624.75
   },
   "2024-01": {
    "trades": 2,
    "sum_r_net": -1.885,
    "net_inr": -12500.8
   },
   "2024-02": {
    "trades": 2,
    "sum_r_net": 0.337,
    "net_inr": 2121.89
   },
   "2024-03": {
    "trades": 2,
    "sum_r_net": -1.071,
    "net_inr": -6581.45
   },
   "2024-04": {
    "trades": 2,
    "sum_r_net": -1.161,
    "net_inr": -6354.06
   },
   "2024-05": {
    "trades": 2,
    "sum_r_net": -0.896,
    "net_inr": -5577.38
   },
   "2024-06": {
    "trades": 2,
    "sum_r_net": 2.221,
    "net_inr": 22596.53
   },
   "2024-07": {
    "trades": 2,
    "sum_r_net": -0.296,
    "net_inr": -2417.33
   },
   "2024-08": {
    "trades": 2,
    "sum_r_net": -1.679,
    "net_inr": -13655.44
   },
   "2024-09": {
    "trades": 2,
    "sum_r_net": 1.011,
    "net_inr": 8263.76
   },
   "2024-10": {
    "trades": 2,
    "sum_r_net": -1.906,
    "net_inr": -13530.23
   },
   "2024-11": {
    "trades": 2,
    "sum_r_net": -1.987,
    "net_inr": -17580.33
   },
   "2024-12": {
    "trades": 2,
    "sum_r_net": -0.596,
    "net_inr": -4690.37
   },
   "2025-01": {
    "trades": 2,
    "sum_r_net": 0.783,
    "net_inr": 7410.88
   },
   "2025-02": {
    "trades": 2,
    "sum_r_net": -1.659,
    "net_inr": -46375.05
   },
   "2025-03": {
    "trades": 2,
    "sum_r_net": -1.852,
    "net_inr": -30735.77
   },
   "2025-04": {
    "trades": 2,
    "sum_r_net": -0.027,
    "net_inr": 6369.02
   },
   "2025-05": {
    "trades": 2,
    "sum_r_net": -0.665,
    "net_inr": -16162.97
   },
   "2025-06": {
    "trades": 2,
    "sum_r_net": -1.169,
    "net_inr": -25435.12
   },
   "2025-07": {
    "trades": 2,
    "sum_r_net": 0.246,
    "net_inr": 2194.21
   },
   "2025-08": {
    "trades": 2,
    "sum_r_net": -1.506,
    "net_inr": -22112.06
   },
   "2025-09": {
    "trades": 2,
    "sum_r_net": -1.935,
    "net_inr": -33311.79
   },
   "2025-10": {
    "trades": 2,
    "sum_r_net": -1.993,
    "net_inr": -31531.36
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
  "orders": 510,
  "flags": {
   "below the strategy's min_contracts": 9,
   "participation over 1 %": 9,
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
    "contract": "NIFTY-14550-CE-2021-02-25",
    "order": "exit",
    "decision_contracts": 17,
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
  "strategy": "opt_tsmom_debit_spread@1",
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
