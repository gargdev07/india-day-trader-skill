# opt_expiry_straddle@1: revision_development stage

Experiment E00301, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 492 | yes |
| average net R | > 0.0 | -0.1384 | **no** |
| profit factor (net) | >= 1.1 | 0.61 | **no** |
| fills realistic | every leg filled at its contract's price, by its rule | 0 | yes |
| costs reconcile | legs complete and closed, values, P&L, costs (reference) and max loss reconcile | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 492,
 "win_rate": 0.3313,
 "avg_r": -0.1139,
 "avg_r_net": -0.1384,
 "sum_r_net": -68.11,
 "profit_factor": 0.61,
 "max_drawdown_r": 70.4,
 "net_inr": -393174.99,
 "costs_inr": 50589.84,
 "avg_hold_days": 0.0,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 54,
   "avg_r_net": -0.0473
  },
  "2021": {
   "trades": 98,
   "avg_r_net": -0.1656
  },
  "2022": {
   "trades": 96,
   "avg_r_net": -0.1098
  },
  "2023": {
   "trades": 100,
   "avg_r_net": -0.1279
  },
  "2024": {
   "trades": 94,
   "avg_r_net": -0.1752
  },
  "2025": {
   "trades": 50,
   "avg_r_net": -0.1907
  }
 },
 "performance": {
  "trades": 492,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -1.513,
  "sortino": -1.591,
  "recovery_factor": -0.968,
  "worst_trade_r": -0.9961,
  "tail_loss_5pct_r": -0.9533,
  "worst_month_r": -6.423,
  "round_trips_per_year": 92.2,
  "turnover_inr_per_year": 877934.0,
  "cost_to_gross_profit": 0.0926,
  "cost_to_total_gross": null,
  "exposure": 0.1632,
  "avg_open_positions": 0.252,
  "max_consecutive_losses": 13,
  "positive_months": 0.2969,
  "monthly": {
   "2020-07": {
    "trades": 10,
    "sum_r_net": -0.999,
    "net_inr": -10782.48
   },
   "2020-08": {
    "trades": 8,
    "sum_r_net": -4.024,
    "net_inr": -20931.63
   },
   "2020-09": {
    "trades": 8,
    "sum_r_net": 2.183,
    "net_inr": 11612.93
   },
   "2020-10": {
    "trades": 10,
    "sum_r_net": 2.881,
    "net_inr": 15228.78
   },
   "2020-11": {
    "trades": 8,
    "sum_r_net": 1.435,
    "net_inr": 8956.59
   },
   "2020-12": {
    "trades": 10,
    "sum_r_net": -4.028,
    "net_inr": -24213.32
   },
   "2021-01": {
    "trades": 8,
    "sum_r_net": -3.964,
    "net_inr": -22626.71
   },
   "2021-02": {
    "trades": 8,
    "sum_r_net": -3.231,
    "net_inr": -19657.73
   },
   "2021-03": {
    "trades": 8,
    "sum_r_net": -1.189,
    "net_inr": -14436.62
   },
   "2021-04": {
    "trades": 6,
    "sum_r_net": -2.515,
    "net_inr": -17994.84
   },
   "2021-05": {
    "trades": 8,
    "sum_r_net": -1.632,
    "net_inr": -11120.89
   },
   "2021-06": {
    "trades": 8,
    "sum_r_net": -1.417,
    "net_inr": -9721.17
   },
   "2021-07": {
    "trades": 8,
    "sum_r_net": -0.199,
    "net_inr": -3721.64
   },
   "2021-08": {
    "trades": 8,
    "sum_r_net": -4.453,
    "net_inr": -17217.3
   },
   "2021-09": {
    "trades": 10,
    "sum_r_net": 3.06,
    "net_inr": 12333.77
   },
   "2021-10": {
    "trades": 8,
    "sum_r_net": 5.162,
    "net_inr": 20832.68
   },
   "2021-11": {
    "trades": 8,
    "sum_r_net": -0.709,
    "net_inr": -4073.79
   },
   "2021-12": {
    "trades": 10,
    "sum_r_net": -5.142,
    "net_inr": -25474.35
   },
   "2022-01": {
    "trades": 6,
    "sum_r_net": -0.78,
    "net_inr": -4471.31
   },
   "2022-02": {
    "trades": 8,
    "sum_r_net": 2.193,
    "net_inr": 28479.8
   },
   "2022-03": {
    "trades": 10,
    "sum_r_net": -3.9,
    "net_inr": -32302.94
   },
   "2022-04": {
    "trades": 8,
    "sum_r_net": 0.365,
    "net_inr": -327.2
   },
   "2022-05": {
    "trades": 8,
    "sum_r_net": 2.542,
    "net_inr": 19743.55
   },
   "2022-06": {
    "trades": 10,
    "sum_r_net": -1.955,
    "net_inr": -10327.39
   },
   "2022-07": {
    "trades": 8,
    "sum_r_net": -0.419,
    "net_inr": -1612.1
   },
   "2022-08": {
    "trades": 8,
    "sum_r_net": -4.18,
    "net_inr": -15890.36
   },
   "2022-09": {
    "trades": 8,
    "sum_r_net": -2.305,
    "net_inr": -13291.89
   },
   "2022-10": {
    "trades": 4,
    "sum_r_net": -1.08,
    "net_inr": -4147.44
   },
   "2022-11": {
    "trades": 8,
    "sum_r_net": -1.12,
    "net_inr": -8421.67
   },
   "2022-12": {
    "trades": 10,
    "sum_r_net": 0.102,
    "net_inr": 503.42
   },
   "2023-01": {
    "trades": 8,
    "sum_r_net": 2.421,
    "net_inr": 6033.34
   },
   "2023-02": {
    "trades": 8,
    "sum_r_net": -6.423,
    "net_inr": -29694.27
   },
   "2023-03": {
    "trades": 10,
    "sum_r_net": -1.148,
    "net_inr": -6880.58
   },
   "2023-04": {
    "trades": 8,
    "sum_r_net": -1.753,
    "net_inr": -4278.63
   },
   "2023-05": {
    "trades": 8,
    "sum_r_net": -3.263,
    "net_inr": -8871.59
   },
   "2023-06": {
    "trades": 8,
    "sum_r_net": 1.471,
    "net_inr": 3846.85
   },
   "2023-07": {
    "trades": 8,
    "sum_r_net": -1.712,
    "net_inr": -4948.49
   },
   "2023-08": {
    "trades": 10,
    "sum_r_net": -1.631,
    "net_inr": -4781.13
   },
   "2023-09": {
    "trades": 7,
    "sum_r_net": 1.958,
    "net_inr": 4610.24
   },
   "2023-10": {
    "trades": 8,
    "sum_r_net": 2.26,
    "net_inr": 6639.47
   },
   "2023-11": {
    "trades": 9,
    "sum_r_net": -2.652,
    "net_inr": -6103.09
   },
   "2023-12": {
    "trades": 8,
    "sum_r_net": -2.315,
    "net_inr": -7985.85
   },
   "2024-01": {
    "trades": 9,
    "sum_r_net": -1.368,
    "net_inr": 3571.48
   },
   "2024-02": {
    "trades": 9,
    "sum_r_net": -4.18,
    "net_inr": -20067.29
   },
   "2024-03": {
    "trades": 8,
    "sum_r_net": -2.986,
    "net_inr": -10963.69
   },
   "2024-04": {
    "trades": 8,
    "sum_r_net": -2.633,
    "net_inr": -9548.54
   },
   "2024-05": {
    "trades": 8,
    "sum_r_net": 3.905,
    "net_inr": 12118.22
   },
   "2024-06": {
    "trades": 8,
    "sum_r_net": 1.296,
    "net_inr": 10634.9
   },
   "2024-07": {
    "trades": 8,
    "sum_r_net": -4.583,
    "net_inr": -19929.22
   },
   "2024-08": {
    "trades": 9,
    "sum_r_net": -3.954,
    "net_inr": -20452.55
   },
   "2024-09": {
    "trades": 8,
    "sum_r_net": 0.96,
    "net_inr": 1879.15
   },
   "2024-10": {
    "trades": 9,
    "sum_r_net": -3.308,
    "net_inr": -20573.42
   },
   "2024-11": {
    "trades": 6,
    "sum_r_net": 1.544,
    "net_inr": 5355.78
   },
   "2024-12": {
    "trades": 4,
    "sum_r_net": -1.164,
    "net_inr": -5099.03
   },
   "2025-01": {
    "trades": 6,
    "sum_r_net": -1.305,
    "net_inr": -4530.44
   },
   "2025-02": {
    "trades": 3,
    "sum_r_net": -1.886,
    "net_inr": -22348.79
   },
   "2025-03": {
    "trades": 5,
    "sum_r_net": 0.239,
    "net_inr": 1347.46
   },
   "2025-04": {
    "trades": 6,
    "sum_r_net": -0.527,
    "net_inr": -4512.89
   },
   "2025-05": {
    "trades": 5,
    "sum_r_net": -0.763,
    "net_inr": -9481.0
   },
   "2025-06": {
    "trades": 5,
    "sum_r_net": 1.805,
    "net_inr": 19841.48
   },
   "2025-07": {
    "trades": 6,
    "sum_r_net": -0.817,
    "net_inr": -15422.6
   },
   "2025-08": {
    "trades": 3,
    "sum_r_net": -2.416,
    "net_inr": -21561.77
   },
   "2025-09": {
    "trades": 6,
    "sum_r_net": -1.144,
    "net_inr": -9952.59
   },
   "2025-10": {
    "trades": 5,
    "sum_r_net": -2.72,
    "net_inr": -25992.66
   }
  }
 },
 "unfilled_attempts": 0,
 "stale_legs": 0,
 "fill_audit": {
  "clean": true,
  "checked": 492,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 492,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "options_liquidity": {
  "orders": 984,
  "flags": {},
  "shown": [],
  "spreads": "not measurable: no bid/ask history",
  "depth": "not measurable: no order-book history",
  "measured_on": "the session before each order"
 },
 "look_ahead_audit": {
  "strategy": "opt_expiry_straddle@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 40,
  "values_compared": 40,
  "engine_trades_compared": 5400
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
