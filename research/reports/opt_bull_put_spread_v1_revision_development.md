# opt_bull_put_spread@1: revision_development stage

Experiment E00118, 2026-11-06. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 55 | **no** |
| average net R | > 0.0 | 0.0569 | yes |
| profit factor (net) | >= 1.1 | 2.82 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 55,
 "win_rate": 0.9091,
 "avg_r": 0.0707,
 "avg_r_net": 0.0569,
 "sum_r_net": 3.13,
 "profit_factor": 2.82,
 "max_drawdown_r": 1.08,
 "net_inr": 32757.22,
 "costs_inr": 5657.58,
 "avg_hold_days": 8.9,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 9,
   "avg_r_net": 0.099
  },
  "2021": {
   "trades": 12,
   "avg_r_net": 0.0992
  },
  "2022": {
   "trades": 8,
   "avg_r_net": 0.0358
  },
  "2023": {
   "trades": 10,
   "avg_r_net": 0.106
  },
  "2024": {
   "trades": 11,
   "avg_r_net": -0.075
  },
  "2025": {
   "trades": 5,
   "avg_r_net": 0.1057
  }
 },
 "performance": {
  "trades": 55,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 1.254,
  "sortino": 1.673,
  "recovery_factor": 2.897,
  "worst_trade_r": -0.5303,
  "tail_loss_5pct_r": -0.4205,
  "worst_month_r": -0.53,
  "round_trips_per_year": 10.3,
  "turnover_inr_per_year": 93676.0,
  "cost_to_gross_profit": 0.1133,
  "cost_to_total_gross": 0.1473,
  "exposure": 0.2689,
  "avg_open_positions": 0.279,
  "max_consecutive_losses": 2,
  "positive_months": 0.7344,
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
    "sum_r_net": 0.167,
    "net_inr": 1626.56
   },
   "2021-01": {
    "trades": 2,
    "sum_r_net": 0.218,
    "net_inr": 2498.78
   },
   "2021-02": {
    "trades": 1,
    "sum_r_net": 0.171,
    "net_inr": 1541.1
   },
   "2021-03": {
    "trades": 1,
    "sum_r_net": 0.195,
    "net_inr": 1551.27
   },
   "2021-04": {
    "trades": 1,
    "sum_r_net": 0.102,
    "net_inr": 894.79
   },
   "2021-05": {
    "trades": 1,
    "sum_r_net": 0.066,
    "net_inr": 727.58
   },
   "2021-06": {
    "trades": 1,
    "sum_r_net": 0.073,
    "net_inr": 614.92
   },
   "2021-07": {
    "trades": 1,
    "sum_r_net": 0.041,
    "net_inr": 234.86
   },
   "2021-08": {
    "trades": 1,
    "sum_r_net": 0.058,
    "net_inr": 326.34
   },
   "2021-09": {
    "trades": 1,
    "sum_r_net": 0.052,
    "net_inr": 269.81
   },
   "2021-10": {
    "trades": 1,
    "sum_r_net": 0.16,
    "net_inr": 1070.47
   },
   "2021-11": {
    "trades": 1,
    "sum_r_net": 0.062,
    "net_inr": 463.89
   },
   "2021-12": {
    "trades": 1,
    "sum_r_net": 0.147,
    "net_inr": 1031.68
   },
   "2022-01": {
    "trades": 1,
    "sum_r_net": 0.066,
    "net_inr": 417.33
   },
   "2022-02": {
    "trades": 1,
    "sum_r_net": 0.044,
    "net_inr": 488.0
   },
   "2022-03": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-04": {
    "trades": 1,
    "sum_r_net": 0.072,
    "net_inr": 746.37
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
    "trades": 1,
    "sum_r_net": 0.073,
    "net_inr": 560.57
   },
   "2022-09": {
    "trades": 1,
    "sum_r_net": 0.106,
    "net_inr": 915.95
   },
   "2022-10": {
    "trades": 1,
    "sum_r_net": 0.125,
    "net_inr": 934.35
   },
   "2022-11": {
    "trades": 1,
    "sum_r_net": 0.073,
    "net_inr": 550.22
   },
   "2022-12": {
    "trades": 1,
    "sum_r_net": -0.352,
    "net_inr": -1991.84
   },
   "2023-01": {
    "trades": 1,
    "sum_r_net": 0.146,
    "net_inr": 829.53
   },
   "2023-02": {
    "trades": 1,
    "sum_r_net": 0.203,
    "net_inr": 1558.34
   },
   "2023-03": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-04": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2023-05": {
    "trades": 1,
    "sum_r_net": 0.116,
    "net_inr": 391.06
   },
   "2023-06": {
    "trades": 1,
    "sum_r_net": 0.167,
    "net_inr": 711.12
   },
   "2023-07": {
    "trades": 1,
    "sum_r_net": 0.075,
    "net_inr": 322.69
   },
   "2023-08": {
    "trades": 1,
    "sum_r_net": 0.022,
    "net_inr": 99.37
   },
   "2023-09": {
    "trades": 1,
    "sum_r_net": 0.08,
    "net_inr": 438.36
   },
   "2023-10": {
    "trades": 1,
    "sum_r_net": 0.075,
    "net_inr": 510.29
   },
   "2023-11": {
    "trades": 1,
    "sum_r_net": 0.051,
    "net_inr": 288.37
   },
   "2023-12": {
    "trades": 1,
    "sum_r_net": 0.139,
    "net_inr": 732.51
   },
   "2024-01": {
    "trades": 1,
    "sum_r_net": 0.134,
    "net_inr": 909.64
   },
   "2024-02": {
    "trades": 1,
    "sum_r_net": 0.052,
    "net_inr": 372.22
   },
   "2024-03": {
    "trades": 1,
    "sum_r_net": 0.072,
    "net_inr": 511.93
   },
   "2024-04": {
    "trades": 1,
    "sum_r_net": 0.068,
    "net_inr": 467.55
   },
   "2024-05": {
    "trades": 1,
    "sum_r_net": -0.267,
    "net_inr": -1597.24
   },
   "2024-06": {
    "trades": 1,
    "sum_r_net": 0.126,
    "net_inr": 1217.03
   },
   "2024-07": {
    "trades": 1,
    "sum_r_net": 0.058,
    "net_inr": 368.35
   },
   "2024-08": {
    "trades": 1,
    "sum_r_net": -0.379,
    "net_inr": -2838.37
   },
   "2024-09": {
    "trades": 1,
    "sum_r_net": 0.105,
    "net_inr": 667.2
   },
   "2024-10": {
    "trades": 1,
    "sum_r_net": -0.53,
    "net_inr": -3944.82
   },
   "2024-11": {
    "trades": 1,
    "sum_r_net": -0.192,
    "net_inr": -1712.08
   },
   "2024-12": {
    "trades": 1,
    "sum_r_net": 0.063,
    "net_inr": 403.02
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
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-06": {
    "trades": 1,
    "sum_r_net": 0.109,
    "net_inr": 3116.46
   },
   "2025-07": {
    "trades": 1,
    "sum_r_net": 0.066,
    "net_inr": 1323.1
   },
   "2025-08": {
    "trades": 1,
    "sum_r_net": 0.216,
    "net_inr": 3799.39
   },
   "2025-09": {
    "trades": 1,
    "sum_r_net": 0.03,
    "net_inr": 624.53
   },
   "2025-10": {
    "trades": 1,
    "sum_r_net": 0.108,
    "net_inr": 1718.08
   }
  }
 },
 "unfilled_attempts": 0,
 "stale_legs": 0,
 "look_ahead_audit": {
  "strategy": "opt_bull_put_spread@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 39,
  "values_compared": 75921,
  "engine_trades_compared": 612
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
