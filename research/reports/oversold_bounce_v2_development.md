# oversold_bounce@2: development stage

Experiment E00271, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 2411 | yes |
| average net R | > 0.0 | 0.0437 | yes |
| profit factor (net) | >= 1.1 | 1.134 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 1 | **no** |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 2411,
 "win_rate": 0.5209,
 "avg_r": 0.1045,
 "avg_r_net": 0.0437,
 "sum_r_net": 105.35,
 "profit_factor": 1.134,
 "max_drawdown_r": 76.12,
 "net_inr": 108690.73,
 "costs_inr": 142173.82,
 "avg_hold_days": 5.2,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 90,
   "avg_r_net": 0.3098
  },
  "2021": {
   "trades": 303,
   "avg_r_net": -0.0112
  },
  "2022": {
   "trades": 666,
   "avg_r_net": 0.0539
  },
  "2023": {
   "trades": 382,
   "avg_r_net": 0.0835
  },
  "2024": {
   "trades": 454,
   "avg_r_net": -0.0525
  },
  "2025": {
   "trades": 516,
   "avg_r_net": 0.0714
  }
 },
 "performance": {
  "trades": 2411,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.485,
  "sortino": 0.894,
  "recovery_factor": 1.384,
  "worst_trade_r": -2.1525,
  "tail_loss_5pct_r": -1.1844,
  "worst_month_r": -24.177,
  "round_trips_per_year": 451.8,
  "turnover_inr_per_year": 18151940.0,
  "cost_to_gross_profit": 0.1504,
  "cost_to_total_gross": 0.5667,
  "exposure": 0.7948,
  "avg_open_positions": 7.715,
  "max_consecutive_losses": 28,
  "positive_months": 0.5312,
  "monthly": {
   "2020-07": {
    "trades": 3,
    "sum_r_net": -1.767,
    "net_inr": -1754.52
   },
   "2020-08": {
    "trades": 4,
    "sum_r_net": 3.067,
    "net_inr": 3064.62
   },
   "2020-09": {
    "trades": 15,
    "sum_r_net": 5.673,
    "net_inr": 5473.28
   },
   "2020-10": {
    "trades": 48,
    "sum_r_net": 14.45,
    "net_inr": 14194.8
   },
   "2020-11": {
    "trades": 15,
    "sum_r_net": 4.68,
    "net_inr": 4579.27
   },
   "2020-12": {
    "trades": 5,
    "sum_r_net": 1.781,
    "net_inr": 1788.16
   },
   "2021-01": {
    "trades": 1,
    "sum_r_net": -1.042,
    "net_inr": -957.87
   },
   "2021-02": {
    "trades": 14,
    "sum_r_net": 7.071,
    "net_inr": 6756.22
   },
   "2021-03": {
    "trades": 16,
    "sum_r_net": 1.563,
    "net_inr": 1395.74
   },
   "2021-04": {
    "trades": 28,
    "sum_r_net": -2.104,
    "net_inr": -1665.38
   },
   "2021-05": {
    "trades": 9,
    "sum_r_net": 5.345,
    "net_inr": 5312.91
   },
   "2021-06": {
    "trades": 2,
    "sum_r_net": 0.228,
    "net_inr": 218.91
   },
   "2021-07": {
    "trades": 8,
    "sum_r_net": -4.563,
    "net_inr": -4417.48
   },
   "2021-08": {
    "trades": 63,
    "sum_r_net": -6.843,
    "net_inr": -6753.4
   },
   "2021-09": {
    "trades": 20,
    "sum_r_net": 5.681,
    "net_inr": 5483.65
   },
   "2021-10": {
    "trades": 11,
    "sum_r_net": -6.683,
    "net_inr": -6565.8
   },
   "2021-11": {
    "trades": 39,
    "sum_r_net": -18.263,
    "net_inr": -18177.53
   },
   "2021-12": {
    "trades": 88,
    "sum_r_net": 12.27,
    "net_inr": 11890.24
   },
   "2022-01": {
    "trades": 10,
    "sum_r_net": -0.31,
    "net_inr": -281.96
   },
   "2022-02": {
    "trades": 81,
    "sum_r_net": -8.425,
    "net_inr": -8711.07
   },
   "2022-03": {
    "trades": 121,
    "sum_r_net": 12.461,
    "net_inr": 11904.83
   },
   "2022-04": {
    "trades": 11,
    "sum_r_net": -3.15,
    "net_inr": -2821.05
   },
   "2022-05": {
    "trades": 142,
    "sum_r_net": -8.617,
    "net_inr": -7052.79
   },
   "2022-06": {
    "trades": 124,
    "sum_r_net": 14.889,
    "net_inr": 14838.81
   },
   "2022-07": {
    "trades": 10,
    "sum_r_net": 2.347,
    "net_inr": 2027.64
   },
   "2022-08": {
    "trades": 3,
    "sum_r_net": 1.606,
    "net_inr": 1527.65
   },
   "2022-09": {
    "trades": 8,
    "sum_r_net": -1.453,
    "net_inr": -1369.66
   },
   "2022-10": {
    "trades": 52,
    "sum_r_net": 12.784,
    "net_inr": 12861.02
   },
   "2022-11": {
    "trades": 34,
    "sum_r_net": 0.714,
    "net_inr": 719.04
   },
   "2022-12": {
    "trades": 27,
    "sum_r_net": 0.254,
    "net_inr": 69.58
   },
   "2023-01": {
    "trades": 79,
    "sum_r_net": -5.861,
    "net_inr": -5522.1
   },
   "2023-02": {
    "trades": 91,
    "sum_r_net": -18.549,
    "net_inr": -17622.59
   },
   "2023-03": {
    "trades": 93,
    "sum_r_net": 12.181,
    "net_inr": 12110.78
   },
   "2023-04": {
    "trades": 45,
    "sum_r_net": 40.12,
    "net_inr": 39483.09
   },
   "2023-05": {
    "trades": 13,
    "sum_r_net": 2.424,
    "net_inr": 2384.72
   },
   "2023-06": {
    "trades": 4,
    "sum_r_net": 1.382,
    "net_inr": 1362.89
   },
   "2023-07": {
    "trades": 11,
    "sum_r_net": -1.063,
    "net_inr": -1112.59
   },
   "2023-08": {
    "trades": 16,
    "sum_r_net": -1.416,
    "net_inr": -1355.27
   },
   "2023-09": {
    "trades": 2,
    "sum_r_net": -0.119,
    "net_inr": -118.49
   },
   "2023-10": {
    "trades": 16,
    "sum_r_net": -0.788,
    "net_inr": -672.62
   },
   "2023-11": {
    "trades": 53,
    "sum_r_net": 20.352,
    "net_inr": 19790.92
   },
   "2023-12": {
    "trades": 4,
    "sum_r_net": 0.092,
    "net_inr": 102.35
   },
   "2024-01": {
    "trades": 13,
    "sum_r_net": -4.462,
    "net_inr": -4156.05
   },
   "2024-02": {
    "trades": 33,
    "sum_r_net": -1.12,
    "net_inr": -604.46
   },
   "2024-03": {
    "trades": 36,
    "sum_r_net": 2.67,
    "net_inr": 2517.57
   },
   "2024-04": {
    "trades": 21,
    "sum_r_net": 5.343,
    "net_inr": 5351.68
   },
   "2024-05": {
    "trades": 24,
    "sum_r_net": 7.469,
    "net_inr": 6778.99
   },
   "2024-06": {
    "trades": 5,
    "sum_r_net": 6.196,
    "net_inr": 6126.36
   },
   "2024-07": {
    "trades": 6,
    "sum_r_net": -1.65,
    "net_inr": -1644.47
   },
   "2024-08": {
    "trades": 21,
    "sum_r_net": -0.989,
    "net_inr": -1025.09
   },
   "2024-09": {
    "trades": 24,
    "sum_r_net": -12.623,
    "net_inr": -12327.62
   },
   "2024-10": {
    "trades": 82,
    "sum_r_net": -19.687,
    "net_inr": -18641.12
   },
   "2024-11": {
    "trades": 141,
    "sum_r_net": 2.95,
    "net_inr": 3561.27
   },
   "2024-12": {
    "trades": 34,
    "sum_r_net": -8.362,
    "net_inr": -7978.22
   },
   "2025-01": {
    "trades": 148,
    "sum_r_net": -24.177,
    "net_inr": -22279.04
   },
   "2025-02": {
    "trades": 103,
    "sum_r_net": -10.894,
    "net_inr": -8987.88
   },
   "2025-03": {
    "trades": 102,
    "sum_r_net": 47.696,
    "net_inr": 46066.68
   },
   "2025-04": {
    "trades": 23,
    "sum_r_net": 14.728,
    "net_inr": 14036.72
   },
   "2025-05": {
    "trades": 4,
    "sum_r_net": 3.182,
    "net_inr": 3173.42
   },
   "2025-06": {
    "trades": 3,
    "sum_r_net": -0.349,
    "net_inr": -333.72
   },
   "2025-07": {
    "trades": 17,
    "sum_r_net": -15.585,
    "net_inr": -14733.6
   },
   "2025-08": {
    "trades": 72,
    "sum_r_net": -4.841,
    "net_inr": -4994.56
   },
   "2025-09": {
    "trades": 30,
    "sum_r_net": 12.259,
    "net_inr": 12044.46
   },
   "2025-10": {
    "trades": 30,
    "sum_r_net": 15.199,
    "net_inr": 14330.46
   }
  }
 },
 "skipped_entries": {
  "total": 50,
  "by_reason": {
   "below 1 share by risk or capital": 50
  }
 },
 "survivorship_check": {
  "clean": true,
  "reason": "",
  "missing_total": 0,
  "missing_shown": [],
  "master_symbols": 2662,
  "candidates": 2891,
  "ended_symbols": 215
 },
 "fill_audit": {
  "clean": false,
  "checked": 2411,
  "problems_total": 1,
  "by_problem": {
   "order larger than 1 % of the day's volume": 1
  },
  "shown": [
   {
    "symbol": "GOLDBETA",
    "entry_date": "2021-02-23",
    "problem": "order larger than 1 % of the day's volume",
    "side": "exit",
    "shares": 1329,
    "volume": 85000
   }
  ]
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 2411,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "oversold_bounce@2",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 759,
  "values_compared": 2572032,
  "engine_trades_compared": 23004
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
