# opt_breakout_long_weekly@1: revision_development stage

Experiment E00297, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 263 | yes |
| average net R | > 0.0 | -0.1882 | **no** |
| profit factor (net) | >= 1.1 | 0.617 | **no** |
| fills realistic | every leg filled at its contract's price, by its rule | 0 | yes |
| costs reconcile | legs complete and closed, values, P&L, costs (reference) and max loss reconcile | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 263,
 "win_rate": 0.3232,
 "avg_r": -0.1756,
 "avg_r_net": -0.1882,
 "sum_r_net": -49.48,
 "profit_factor": 0.617,
 "max_drawdown_r": 58.16,
 "net_inr": -269728.64,
 "costs_inr": 14784.38,
 "avg_hold_days": 3.4,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 30,
   "avg_r_net": 0.239
  },
  "2021": {
   "trades": 53,
   "avg_r_net": -0.3017
  },
  "2022": {
   "trades": 54,
   "avg_r_net": -0.1619
  },
  "2023": {
   "trades": 56,
   "avg_r_net": -0.1778
  },
  "2024": {
   "trades": 44,
   "avg_r_net": -0.358
  },
  "2025": {
   "trades": 26,
   "avg_r_net": -0.2389
  }
 },
 "performance": {
  "trades": 263,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -1.233,
  "sortino": -1.533,
  "recovery_factor": -0.851,
  "worst_trade_r": -1.0179,
  "tail_loss_5pct_r": -1.008,
  "worst_month_r": -4.01,
  "round_trips_per_year": 49.3,
  "turnover_inr_per_year": 506738.0,
  "cost_to_gross_profit": 0.0327,
  "cost_to_total_gross": null,
  "exposure": 0.4048,
  "avg_open_positions": 0.599,
  "max_consecutive_losses": 15,
  "positive_months": 0.2812,
  "monthly": {
   "2020-07": {
    "trades": 6,
    "sum_r_net": -2.658,
    "net_inr": -18503.65
   },
   "2020-08": {
    "trades": 3,
    "sum_r_net": 0.05,
    "net_inr": -6.66
   },
   "2020-09": {
    "trades": 6,
    "sum_r_net": -0.585,
    "net_inr": -3878.62
   },
   "2020-10": {
    "trades": 3,
    "sum_r_net": 1.089,
    "net_inr": 8977.22
   },
   "2020-11": {
    "trades": 4,
    "sum_r_net": 8.0,
    "net_inr": 67178.54
   },
   "2020-12": {
    "trades": 8,
    "sum_r_net": 1.275,
    "net_inr": 4940.19
   },
   "2021-01": {
    "trades": 4,
    "sum_r_net": -0.31,
    "net_inr": -1170.74
   },
   "2021-02": {
    "trades": 6,
    "sum_r_net": -1.511,
    "net_inr": -13991.11
   },
   "2021-03": {
    "trades": 4,
    "sum_r_net": -2.358,
    "net_inr": -17670.31
   },
   "2021-04": {
    "trades": 3,
    "sum_r_net": -2.06,
    "net_inr": -13145.05
   },
   "2021-05": {
    "trades": 2,
    "sum_r_net": -0.749,
    "net_inr": -5754.64
   },
   "2021-06": {
    "trades": 6,
    "sum_r_net": -2.953,
    "net_inr": -17926.57
   },
   "2021-07": {
    "trades": 3,
    "sum_r_net": -2.974,
    "net_inr": -10855.42
   },
   "2021-08": {
    "trades": 4,
    "sum_r_net": -0.711,
    "net_inr": -3448.8
   },
   "2021-09": {
    "trades": 8,
    "sum_r_net": -1.834,
    "net_inr": -16707.84
   },
   "2021-10": {
    "trades": 5,
    "sum_r_net": 1.433,
    "net_inr": 3612.97
   },
   "2021-11": {
    "trades": 3,
    "sum_r_net": 0.978,
    "net_inr": 4084.51
   },
   "2021-12": {
    "trades": 5,
    "sum_r_net": -2.938,
    "net_inr": -12043.43
   },
   "2022-01": {
    "trades": 5,
    "sum_r_net": 1.069,
    "net_inr": 6504.41
   },
   "2022-02": {
    "trades": 3,
    "sum_r_net": -2.854,
    "net_inr": -18996.72
   },
   "2022-03": {
    "trades": 4,
    "sum_r_net": -1.869,
    "net_inr": -21559.76
   },
   "2022-04": {
    "trades": 3,
    "sum_r_net": -0.86,
    "net_inr": -4253.3
   },
   "2022-05": {
    "trades": 5,
    "sum_r_net": -2.094,
    "net_inr": -7753.12
   },
   "2022-06": {
    "trades": 2,
    "sum_r_net": -1.574,
    "net_inr": -12948.09
   },
   "2022-07": {
    "trades": 4,
    "sum_r_net": 3.37,
    "net_inr": 3725.1
   },
   "2022-08": {
    "trades": 8,
    "sum_r_net": 1.275,
    "net_inr": 8457.62
   },
   "2022-09": {
    "trades": 3,
    "sum_r_net": 1.153,
    "net_inr": 10943.11
   },
   "2022-10": {
    "trades": 4,
    "sum_r_net": -4.01,
    "net_inr": -20862.43
   },
   "2022-11": {
    "trades": 8,
    "sum_r_net": 0.314,
    "net_inr": 1140.81
   },
   "2022-12": {
    "trades": 5,
    "sum_r_net": -2.664,
    "net_inr": -11439.56
   },
   "2023-01": {
    "trades": 2,
    "sum_r_net": -1.081,
    "net_inr": -4271.66
   },
   "2023-02": {
    "trades": 2,
    "sum_r_net": -1.227,
    "net_inr": -9734.19
   },
   "2023-03": {
    "trades": 7,
    "sum_r_net": -1.752,
    "net_inr": -3212.28
   },
   "2023-04": {
    "trades": 3,
    "sum_r_net": -1.499,
    "net_inr": -5180.13
   },
   "2023-05": {
    "trades": 8,
    "sum_r_net": -2.219,
    "net_inr": -6603.78
   },
   "2023-06": {
    "trades": 2,
    "sum_r_net": -1.527,
    "net_inr": -5040.47
   },
   "2023-07": {
    "trades": 8,
    "sum_r_net": -0.34,
    "net_inr": -87.02
   },
   "2023-08": {
    "trades": 6,
    "sum_r_net": -3.999,
    "net_inr": -11728.9
   },
   "2023-09": {
    "trades": 4,
    "sum_r_net": -0.004,
    "net_inr": -1772.99
   },
   "2023-10": {
    "trades": 4,
    "sum_r_net": 1.286,
    "net_inr": 4156.74
   },
   "2023-11": {
    "trades": 2,
    "sum_r_net": -0.874,
    "net_inr": -2731.12
   },
   "2023-12": {
    "trades": 6,
    "sum_r_net": 5.263,
    "net_inr": 26858.05
   },
   "2024-01": {
    "trades": 5,
    "sum_r_net": -2.614,
    "net_inr": -10283.65
   },
   "2024-02": {
    "trades": 3,
    "sum_r_net": -2.331,
    "net_inr": -10576.29
   },
   "2024-03": {
    "trades": 3,
    "sum_r_net": -0.857,
    "net_inr": -4130.35
   },
   "2024-04": {
    "trades": 3,
    "sum_r_net": -2.236,
    "net_inr": -10262.49
   },
   "2024-05": {
    "trades": 2,
    "sum_r_net": -1.876,
    "net_inr": -7010.94
   },
   "2024-06": {
    "trades": 4,
    "sum_r_net": 1.106,
    "net_inr": 2272.75
   },
   "2024-07": {
    "trades": 7,
    "sum_r_net": -2.566,
    "net_inr": -20519.36
   },
   "2024-08": {
    "trades": 2,
    "sum_r_net": -1.425,
    "net_inr": -2942.96
   },
   "2024-09": {
    "trades": 6,
    "sum_r_net": 1.699,
    "net_inr": 11289.28
   },
   "2024-10": {
    "trades": 5,
    "sum_r_net": -2.262,
    "net_inr": -8541.09
   },
   "2024-11": {
    "trades": 3,
    "sum_r_net": -1.617,
    "net_inr": -8308.15
   },
   "2024-12": {
    "trades": 3,
    "sum_r_net": -2.761,
    "net_inr": -11241.3
   },
   "2025-01": {
    "trades": 4,
    "sum_r_net": -1.279,
    "net_inr": -173.81
   },
   "2025-02": {
    "trades": 2,
    "sum_r_net": 0.409,
    "net_inr": 10472.03
   },
   "2025-03": {
    "trades": 3,
    "sum_r_net": 4.591,
    "net_inr": 43527.24
   },
   "2025-04": {
    "trades": 3,
    "sum_r_net": 0.209,
    "net_inr": 5284.38
   },
   "2025-05": {
    "trades": 4,
    "sum_r_net": -3.146,
    "net_inr": -41435.35
   },
   "2025-06": {
    "trades": 1,
    "sum_r_net": -0.406,
    "net_inr": -4662.71
   },
   "2025-07": {
    "trades": 4,
    "sum_r_net": -3.005,
    "net_inr": -32998.69
   },
   "2025-08": {
    "trades": 2,
    "sum_r_net": -1.428,
    "net_inr": -14987.93
   },
   "2025-09": {
    "trades": 1,
    "sum_r_net": -0.805,
    "net_inr": -8113.46
   },
   "2025-10": {
    "trades": 2,
    "sum_r_net": -1.35,
    "net_inr": -13686.7
   }
  }
 },
 "unfilled_attempts": 0,
 "stale_legs": 0,
 "fill_audit": {
  "clean": true,
  "checked": 263,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 263,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "options_liquidity": {
  "orders": 522,
  "flags": {},
  "shown": [],
  "spreads": "not measurable: no bid/ask history",
  "depth": "not measurable: no order-book history",
  "measured_on": "the session before each order"
 },
 "look_ahead_audit": {
  "strategy": "opt_breakout_long_weekly@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 40,
  "values_compared": 112747,
  "engine_trades_compared": 2892
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
