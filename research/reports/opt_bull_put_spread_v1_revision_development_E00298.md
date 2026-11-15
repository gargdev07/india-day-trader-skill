# opt_bull_put_spread@1: revision_development stage

Experiment E00298, 2026-11-16. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 103 | yes |
| average net R | > 0.0 | 0.0504 | yes |
| profit factor (net) | >= 1.1 | 2.463 | yes |
| fills realistic | every leg filled at its contract's price, by its rule | 0 | yes |
| costs reconcile | legs complete and closed, values, P&L, costs (reference) and max loss reconcile | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 103,
 "win_rate": 0.9029,
 "avg_r": 0.0628,
 "avg_r_net": 0.0504,
 "sum_r_net": 5.19,
 "profit_factor": 2.463,
 "max_drawdown_r": 1.06,
 "net_inr": 63659.7,
 "costs_inr": 10644.2,
 "avg_hold_days": 10.6,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 9,
   "avg_r_net": 0.0987
  },
  "2021": {
   "trades": 23,
   "avg_r_net": 0.0621
  },
  "2022": {
   "trades": 17,
   "avg_r_net": 0.0326
  },
  "2023": {
   "trades": 20,
   "avg_r_net": 0.078
  },
  "2024": {
   "trades": 23,
   "avg_r_net": -0.0106
  },
  "2025": {
   "trades": 11,
   "avg_r_net": 0.0916
  }
 },
 "performance": {
  "trades": 103,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 1.426,
  "sortino": 2.051,
  "recovery_factor": 4.922,
  "worst_trade_r": -0.7613,
  "tail_loss_5pct_r": -0.4576,
  "worst_month_r": -0.674,
  "round_trips_per_year": 19.3,
  "turnover_inr_per_year": 189545.0,
  "cost_to_gross_profit": 0.1036,
  "cost_to_total_gross": 0.1433,
  "exposure": 0.4043,
  "avg_open_positions": 0.614,
  "max_consecutive_losses": 2,
  "positive_months": 0.7188,
  "monthly": {
   "2020-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2020-08": {
    "trades": 1,
    "sum_r_net": 0.094,
    "net_inr": 1087.29
   },
   "2020-09": {
    "trades": 1,
    "sum_r_net": 0.052,
    "net_inr": 405.89
   },
   "2020-10": {
    "trades": 1,
    "sum_r_net": 0.088,
    "net_inr": 673.65
   },
   "2020-11": {
    "trades": 2,
    "sum_r_net": 0.271,
    "net_inr": 3829.76
   },
   "2020-12": {
    "trades": 2,
    "sum_r_net": 0.165,
    "net_inr": 1598.53
   },
   "2021-01": {
    "trades": 2,
    "sum_r_net": 0.218,
    "net_inr": 2498.78
   },
   "2021-02": {
    "trades": 2,
    "sum_r_net": 0.338,
    "net_inr": 5177.68
   },
   "2021-03": {
    "trades": 2,
    "sum_r_net": -0.567,
    "net_inr": -6460.64
   },
   "2021-04": {
    "trades": 2,
    "sum_r_net": 0.345,
    "net_inr": 4320.86
   },
   "2021-05": {
    "trades": 2,
    "sum_r_net": 0.292,
    "net_inr": 4756.26
   },
   "2021-06": {
    "trades": 2,
    "sum_r_net": 0.155,
    "net_inr": 1775.18
   },
   "2021-07": {
    "trades": 2,
    "sum_r_net": 0.104,
    "net_inr": 802.25
   },
   "2021-08": {
    "trades": 2,
    "sum_r_net": 0.14,
    "net_inr": 1158.47
   },
   "2021-09": {
    "trades": 2,
    "sum_r_net": 0.13,
    "net_inr": 928.82
   },
   "2021-10": {
    "trades": 2,
    "sum_r_net": 0.315,
    "net_inr": 2801.71
   },
   "2021-11": {
    "trades": 2,
    "sum_r_net": -0.12,
    "net_inr": -1523.06
   },
   "2021-12": {
    "trades": 2,
    "sum_r_net": 0.232,
    "net_inr": 1851.69
   },
   "2022-01": {
    "trades": 2,
    "sum_r_net": 0.098,
    "net_inr": 740.17
   },
   "2022-02": {
    "trades": 2,
    "sum_r_net": 0.128,
    "net_inr": 2056.27
   },
   "2022-03": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-04": {
    "trades": 2,
    "sum_r_net": -0.244,
    "net_inr": -2838.31
   },
   "2022-05": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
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
    "trades": 2,
    "sum_r_net": 0.134,
    "net_inr": 1090.57
   },
   "2022-09": {
    "trades": 2,
    "sum_r_net": 0.178,
    "net_inr": 1584.02
   },
   "2022-10": {
    "trades": 2,
    "sum_r_net": 0.223,
    "net_inr": 1887.49
   },
   "2022-11": {
    "trades": 2,
    "sum_r_net": 0.174,
    "net_inr": 1555.86
   },
   "2022-12": {
    "trades": 2,
    "sum_r_net": -0.306,
    "net_inr": -1648.19
   },
   "2023-01": {
    "trades": 2,
    "sum_r_net": 0.236,
    "net_inr": 1571.04
   },
   "2023-02": {
    "trades": 2,
    "sum_r_net": 0.358,
    "net_inr": 3176.81
   },
   "2023-03": {
    "trades": 1,
    "sum_r_net": 0.054,
    "net_inr": 431.59
   },
   "2023-04": {
    "trades": 1,
    "sum_r_net": 0.093,
    "net_inr": 526.11
   },
   "2023-05": {
    "trades": 2,
    "sum_r_net": 0.179,
    "net_inr": 788.98
   },
   "2023-06": {
    "trades": 2,
    "sum_r_net": 0.218,
    "net_inr": 1045.03
   },
   "2023-07": {
    "trades": 2,
    "sum_r_net": 0.151,
    "net_inr": 789.49
   },
   "2023-08": {
    "trades": 2,
    "sum_r_net": -0.142,
    "net_inr": -1002.84
   },
   "2023-09": {
    "trades": 2,
    "sum_r_net": 0.142,
    "net_inr": 837.28
   },
   "2023-10": {
    "trades": 2,
    "sum_r_net": 0.147,
    "net_inr": 1040.39
   },
   "2023-11": {
    "trades": 1,
    "sum_r_net": 0.051,
    "net_inr": 288.37
   },
   "2023-12": {
    "trades": 2,
    "sum_r_net": 0.174,
    "net_inr": 972.55
   },
   "2024-01": {
    "trades": 2,
    "sum_r_net": 0.211,
    "net_inr": 1639.12
   },
   "2024-02": {
    "trades": 2,
    "sum_r_net": 0.144,
    "net_inr": 1083.4
   },
   "2024-03": {
    "trades": 2,
    "sum_r_net": 0.154,
    "net_inr": 1205.68
   },
   "2024-04": {
    "trades": 2,
    "sum_r_net": 0.147,
    "net_inr": 826.26
   },
   "2024-05": {
    "trades": 2,
    "sum_r_net": -0.674,
    "net_inr": -4355.14
   },
   "2024-06": {
    "trades": 2,
    "sum_r_net": 0.199,
    "net_inr": 2075.3
   },
   "2024-07": {
    "trades": 2,
    "sum_r_net": 0.089,
    "net_inr": 604.15
   },
   "2024-08": {
    "trades": 2,
    "sum_r_net": -0.288,
    "net_inr": -1930.27
   },
   "2024-09": {
    "trades": 2,
    "sum_r_net": 0.205,
    "net_inr": 1693.97
   },
   "2024-10": {
    "trades": 2,
    "sum_r_net": -0.394,
    "net_inr": -2579.94
   },
   "2024-11": {
    "trades": 2,
    "sum_r_net": -0.038,
    "net_inr": 262.62
   },
   "2024-12": {
    "trades": 2,
    "sum_r_net": 0.133,
    "net_inr": 1129.3
   },
   "2025-01": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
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
    "trades": 1,
    "sum_r_net": 0.075,
    "net_inr": 2079.65
   },
   "2025-06": {
    "trades": 2,
    "sum_r_net": 0.197,
    "net_inr": 5215.87
   },
   "2025-07": {
    "trades": 2,
    "sum_r_net": 0.131,
    "net_inr": 2961.24
   },
   "2025-08": {
    "trades": 2,
    "sum_r_net": 0.321,
    "net_inr": 5958.48
   },
   "2025-09": {
    "trades": 2,
    "sum_r_net": 0.096,
    "net_inr": 1805.74
   },
   "2025-10": {
    "trades": 2,
    "sum_r_net": 0.187,
    "net_inr": 3408.47
   }
  }
 },
 "unfilled_attempts": 0,
 "stale_legs": 2,
 "fill_audit": {
  "clean": true,
  "checked": 103,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 103,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "options_liquidity": {
  "orders": 411,
  "flags": {
   "below the strategy's min_contracts": 1,
   "participation over 1 %": 1
  },
  "shown": [
   {
    "symbol": "BANKNIFTY",
    "contract": "BANKNIFTY-27800-PE-2020-12-31",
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
  "strategy": "opt_bull_put_spread@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 39,
  "values_compared": 75921,
  "engine_trades_compared": 1088
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
