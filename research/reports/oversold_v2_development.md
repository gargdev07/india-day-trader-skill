# oversold@2: development stage

Experiment E00270, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 2699 | yes |
| average net R | > 0.0 | 0.0653 | yes |
| profit factor (net) | >= 1.1 | 1.18 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 2 | **no** |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 2699,
 "win_rate": 0.5213,
 "avg_r": 0.1258,
 "avg_r_net": 0.0653,
 "sum_r_net": 176.21,
 "profit_factor": 1.18,
 "max_drawdown_r": 83.2,
 "net_inr": 176721.12,
 "costs_inr": 158213.67,
 "avg_hold_days": 4.8,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 95,
   "avg_r_net": 0.4154
  },
  "2021": {
   "trades": 336,
   "avg_r_net": 0.0515
  },
  "2022": {
   "trades": 775,
   "avg_r_net": -0.0189
  },
  "2023": {
   "trades": 443,
   "avg_r_net": -0.0064
  },
  "2024": {
   "trades": 491,
   "avg_r_net": 0.017
  },
  "2025": {
   "trades": 559,
   "avg_r_net": 0.23
  }
 },
 "performance": {
  "trades": 2699,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.64,
  "sortino": 1.109,
  "recovery_factor": 2.118,
  "worst_trade_r": -3.271,
  "tail_loss_5pct_r": -1.2318,
  "worst_month_r": -42.434,
  "round_trips_per_year": 505.8,
  "turnover_inr_per_year": 20566113.0,
  "cost_to_gross_profit": 0.1305,
  "cost_to_total_gross": 0.4724,
  "exposure": 0.8122,
  "avg_open_positions": 8.076,
  "max_consecutive_losses": 70,
  "positive_months": 0.6094,
  "monthly": {
   "2020-07": {
    "trades": 4,
    "sum_r_net": 2.436,
    "net_inr": 2388.48
   },
   "2020-08": {
    "trades": 3,
    "sum_r_net": 0.947,
    "net_inr": 932.72
   },
   "2020-09": {
    "trades": 33,
    "sum_r_net": -0.148,
    "net_inr": -266.57
   },
   "2020-10": {
    "trades": 35,
    "sum_r_net": 19.22,
    "net_inr": 18743.85
   },
   "2020-11": {
    "trades": 15,
    "sum_r_net": 12.825,
    "net_inr": 12653.6
   },
   "2020-12": {
    "trades": 5,
    "sum_r_net": 4.181,
    "net_inr": 4155.41
   },
   "2021-01": {
    "trades": 5,
    "sum_r_net": -4.345,
    "net_inr": -4216.83
   },
   "2021-02": {
    "trades": 15,
    "sum_r_net": 6.196,
    "net_inr": 6133.51
   },
   "2021-03": {
    "trades": 17,
    "sum_r_net": 4.788,
    "net_inr": 4500.98
   },
   "2021-04": {
    "trades": 29,
    "sum_r_net": 2.615,
    "net_inr": 2694.03
   },
   "2021-05": {
    "trades": 7,
    "sum_r_net": 4.735,
    "net_inr": 4490.76
   },
   "2021-06": {
    "trades": 3,
    "sum_r_net": 1.994,
    "net_inr": 1940.49
   },
   "2021-07": {
    "trades": 11,
    "sum_r_net": -3.711,
    "net_inr": -3627.89
   },
   "2021-08": {
    "trades": 71,
    "sum_r_net": -2.11,
    "net_inr": -2044.36
   },
   "2021-09": {
    "trades": 14,
    "sum_r_net": 7.209,
    "net_inr": 6966.72
   },
   "2021-10": {
    "trades": 21,
    "sum_r_net": -4.344,
    "net_inr": -4303.69
   },
   "2021-11": {
    "trades": 47,
    "sum_r_net": -14.332,
    "net_inr": -14150.75
   },
   "2021-12": {
    "trades": 92,
    "sum_r_net": 15.42,
    "net_inr": 14689.11
   },
   "2022-01": {
    "trades": 31,
    "sum_r_net": -17.348,
    "net_inr": -16712.1
   },
   "2022-02": {
    "trades": 94,
    "sum_r_net": -5.774,
    "net_inr": -6552.36
   },
   "2022-03": {
    "trades": 116,
    "sum_r_net": 35.733,
    "net_inr": 34954.87
   },
   "2022-04": {
    "trades": 12,
    "sum_r_net": -8.148,
    "net_inr": -7692.71
   },
   "2022-05": {
    "trades": 195,
    "sum_r_net": -42.434,
    "net_inr": -39596.79
   },
   "2022-06": {
    "trades": 125,
    "sum_r_net": 0.274,
    "net_inr": -233.12
   },
   "2022-07": {
    "trades": 10,
    "sum_r_net": 1.738,
    "net_inr": 954.86
   },
   "2022-08": {
    "trades": 2,
    "sum_r_net": 2.241,
    "net_inr": 2229.38
   },
   "2022-09": {
    "trades": 17,
    "sum_r_net": -9.127,
    "net_inr": -8722.16
   },
   "2022-10": {
    "trades": 58,
    "sum_r_net": 14.09,
    "net_inr": 14190.91
   },
   "2022-11": {
    "trades": 39,
    "sum_r_net": 3.302,
    "net_inr": 3471.8
   },
   "2022-12": {
    "trades": 77,
    "sum_r_net": 13.132,
    "net_inr": 12930.27
   },
   "2023-01": {
    "trades": 60,
    "sum_r_net": -38.087,
    "net_inr": -36721.28
   },
   "2023-02": {
    "trades": 112,
    "sum_r_net": -14.031,
    "net_inr": -13245.0
   },
   "2023-03": {
    "trades": 99,
    "sum_r_net": 5.664,
    "net_inr": 5232.54
   },
   "2023-04": {
    "trades": 40,
    "sum_r_net": 35.711,
    "net_inr": 35382.91
   },
   "2023-05": {
    "trades": 15,
    "sum_r_net": -2.156,
    "net_inr": -2041.87
   },
   "2023-06": {
    "trades": 4,
    "sum_r_net": -0.721,
    "net_inr": -722.8
   },
   "2023-07": {
    "trades": 11,
    "sum_r_net": 2.729,
    "net_inr": 2676.77
   },
   "2023-08": {
    "trades": 18,
    "sum_r_net": -3.61,
    "net_inr": -3409.56
   },
   "2023-09": {
    "trades": 6,
    "sum_r_net": -0.881,
    "net_inr": -857.98
   },
   "2023-10": {
    "trades": 33,
    "sum_r_net": -4.958,
    "net_inr": -4786.86
   },
   "2023-11": {
    "trades": 42,
    "sum_r_net": 18.164,
    "net_inr": 17602.31
   },
   "2023-12": {
    "trades": 6,
    "sum_r_net": 0.239,
    "net_inr": 125.97
   },
   "2024-01": {
    "trades": 19,
    "sum_r_net": -0.166,
    "net_inr": 526.22
   },
   "2024-02": {
    "trades": 27,
    "sum_r_net": -0.321,
    "net_inr": -290.97
   },
   "2024-03": {
    "trades": 43,
    "sum_r_net": 7.641,
    "net_inr": 7411.48
   },
   "2024-04": {
    "trades": 17,
    "sum_r_net": 0.71,
    "net_inr": 718.83
   },
   "2024-05": {
    "trades": 24,
    "sum_r_net": 0.664,
    "net_inr": 485.46
   },
   "2024-06": {
    "trades": 5,
    "sum_r_net": 8.128,
    "net_inr": 7990.24
   },
   "2024-07": {
    "trades": 6,
    "sum_r_net": 2.409,
    "net_inr": 2385.04
   },
   "2024-08": {
    "trades": 25,
    "sum_r_net": 9.073,
    "net_inr": 8946.61
   },
   "2024-09": {
    "trades": 27,
    "sum_r_net": -0.98,
    "net_inr": -939.41
   },
   "2024-10": {
    "trades": 108,
    "sum_r_net": -14.405,
    "net_inr": -13880.79
   },
   "2024-11": {
    "trades": 134,
    "sum_r_net": 7.589,
    "net_inr": 7218.6
   },
   "2024-12": {
    "trades": 37,
    "sum_r_net": -10.219,
    "net_inr": -9783.93
   },
   "2025-01": {
    "trades": 173,
    "sum_r_net": 25.686,
    "net_inr": 26236.11
   },
   "2025-02": {
    "trades": 92,
    "sum_r_net": 6.96,
    "net_inr": 8372.61
   },
   "2025-03": {
    "trades": 109,
    "sum_r_net": 61.959,
    "net_inr": 60356.26
   },
   "2025-04": {
    "trades": 25,
    "sum_r_net": 9.825,
    "net_inr": 9179.9
   },
   "2025-05": {
    "trades": 5,
    "sum_r_net": 0.861,
    "net_inr": 965.27
   },
   "2025-06": {
    "trades": 3,
    "sum_r_net": -0.129,
    "net_inr": -119.35
   },
   "2025-07": {
    "trades": 23,
    "sum_r_net": -13.502,
    "net_inr": -12912.79
   },
   "2025-08": {
    "trades": 81,
    "sum_r_net": 1.495,
    "net_inr": 1584.58
   },
   "2025-09": {
    "trades": 34,
    "sum_r_net": 16.318,
    "net_inr": 15911.12
   },
   "2025-10": {
    "trades": 33,
    "sum_r_net": 17.299,
    "net_inr": 16222.46
   }
  }
 },
 "skipped_entries": {
  "total": 85,
  "by_reason": {
   "below 1 share by risk or capital": 85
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
  "checked": 2699,
  "problems_total": 2,
  "by_problem": {
   "order larger than 1 % of the day's volume": 2
  },
  "shown": [
   {
    "symbol": "GOLDBETA",
    "entry_date": "2021-02-04",
    "problem": "order larger than 1 % of the day's volume",
    "side": "exit",
    "shares": 1314,
    "volume": 128200
   },
   {
    "symbol": "GOLDBETA",
    "entry_date": "2021-02-22",
    "problem": "order larger than 1 % of the day's volume",
    "side": "exit",
    "shares": 1327,
    "volume": 85000
   }
  ]
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 2699,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "oversold@2",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 777,
  "values_compared": 2634846,
  "engine_trades_compared": 25944
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
