# oversold@2: revision_development stage

Experiment E00523, 2026-12-13. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 2713 | yes |
| average net R | > 0.0 | 0.0644 | yes |
| profit factor (net) | >= 1.1 | 1.177 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 2713,
 "win_rate": 0.5212,
 "avg_r": 0.1247,
 "avg_r_net": 0.0644,
 "sum_r_net": 174.63,
 "profit_factor": 1.177,
 "max_drawdown_r": 82.42,
 "net_inr": 174568.49,
 "costs_inr": 158656.38,
 "avg_hold_days": 4.8,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 92,
   "avg_r_net": 0.3863
  },
  "2021": {
   "trades": 334,
   "avg_r_net": 0.051
  },
  "2022": {
   "trades": 783,
   "avg_r_net": -0.0157
  },
  "2023": {
   "trades": 446,
   "avg_r_net": -0.0093
  },
  "2024": {
   "trades": 496,
   "avg_r_net": 0.0162
  },
  "2025": {
   "trades": 562,
   "avg_r_net": 0.2322
  }
 },
 "performance": {
  "trades": 2713,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.636,
  "sortino": 1.103,
  "recovery_factor": 2.119,
  "worst_trade_r": -3.271,
  "tail_loss_5pct_r": -1.2301,
  "worst_month_r": -41.936,
  "round_trips_per_year": 508.4,
  "turnover_inr_per_year": 20615251.0,
  "cost_to_gross_profit": 0.1304,
  "cost_to_total_gross": 0.4761,
  "exposure": 0.8035,
  "avg_open_positions": 8.114,
  "max_consecutive_losses": 70,
  "positive_months": 0.6406,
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
    "trades": 34,
    "sum_r_net": 18.936,
    "net_inr": 18461.65
   },
   "2020-11": {
    "trades": 14,
    "sum_r_net": 9.89,
    "net_inr": 9718.82
   },
   "2020-12": {
    "trades": 4,
    "sum_r_net": 3.484,
    "net_inr": 3459.42
   },
   "2021-01": {
    "trades": 5,
    "sum_r_net": -4.345,
    "net_inr": -4216.83
   },
   "2021-02": {
    "trades": 12,
    "sum_r_net": 5.439,
    "net_inr": 5376.05
   },
   "2021-03": {
    "trades": 15,
    "sum_r_net": 5.54,
    "net_inr": 5252.05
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
    "trades": 22,
    "sum_r_net": -5.417,
    "net_inr": -5344.48
   },
   "2021-11": {
    "trades": 48,
    "sum_r_net": -14.168,
    "net_inr": -13989.99
   },
   "2021-12": {
    "trades": 93,
    "sum_r_net": 16.043,
    "net_inr": 15309.28
   },
   "2022-01": {
    "trades": 31,
    "sum_r_net": -17.347,
    "net_inr": -16752.63
   },
   "2022-02": {
    "trades": 95,
    "sum_r_net": -5.188,
    "net_inr": -5966.18
   },
   "2022-03": {
    "trades": 116,
    "sum_r_net": 35.733,
    "net_inr": 34955.04
   },
   "2022-04": {
    "trades": 12,
    "sum_r_net": -8.148,
    "net_inr": -7693.07
   },
   "2022-05": {
    "trades": 194,
    "sum_r_net": -41.936,
    "net_inr": -39175.88
   },
   "2022-06": {
    "trades": 126,
    "sum_r_net": 2.34,
    "net_inr": 1846.03
   },
   "2022-07": {
    "trades": 12,
    "sum_r_net": 0.239,
    "net_inr": -517.0
   },
   "2022-08": {
    "trades": 3,
    "sum_r_net": 4.17,
    "net_inr": 4151.24
   },
   "2022-09": {
    "trades": 17,
    "sum_r_net": -9.127,
    "net_inr": -8722.16
   },
   "2022-10": {
    "trades": 58,
    "sum_r_net": 13.808,
    "net_inr": 13909.45
   },
   "2022-11": {
    "trades": 39,
    "sum_r_net": 3.302,
    "net_inr": 3471.8
   },
   "2022-12": {
    "trades": 80,
    "sum_r_net": 12.326,
    "net_inr": 12122.61
   },
   "2023-01": {
    "trades": 61,
    "sum_r_net": -38.267,
    "net_inr": -36897.63
   },
   "2023-02": {
    "trades": 112,
    "sum_r_net": -14.031,
    "net_inr": -13245.0
   },
   "2023-03": {
    "trades": 101,
    "sum_r_net": 4.336,
    "net_inr": 3912.28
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
    "trades": 34,
    "sum_r_net": -4.972,
    "net_inr": -4800.83
   },
   "2023-11": {
    "trades": 42,
    "sum_r_net": 18.164,
    "net_inr": 17602.6
   },
   "2023-12": {
    "trades": 6,
    "sum_r_net": 0.239,
    "net_inr": 125.97
   },
   "2024-01": {
    "trades": 20,
    "sum_r_net": 0.81,
    "net_inr": 1465.96
   },
   "2024-02": {
    "trades": 27,
    "sum_r_net": -0.321,
    "net_inr": -290.97
   },
   "2024-03": {
    "trades": 45,
    "sum_r_net": 6.212,
    "net_inr": 5988.05
   },
   "2024-04": {
    "trades": 18,
    "sum_r_net": 0.803,
    "net_inr": 810.71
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
    "trades": 26,
    "sum_r_net": 9.122,
    "net_inr": 8995.01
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
    "sum_r_net": 62.372,
    "net_inr": 60781.46
   },
   "2025-04": {
    "trades": 25,
    "sum_r_net": 9.825,
    "net_inr": 9179.56
   },
   "2025-05": {
    "trades": 5,
    "sum_r_net": 0.861,
    "net_inr": 965.27
   },
   "2025-06": {
    "trades": 4,
    "sum_r_net": 1.713,
    "net_inr": 1232.19
   },
   "2025-07": {
    "trades": 23,
    "sum_r_net": -13.502,
    "net_inr": -12912.79
   },
   "2025-08": {
    "trades": 82,
    "sum_r_net": 0.417,
    "net_inr": 509.27
   },
   "2025-09": {
    "trades": 34,
    "sum_r_net": 16.318,
    "net_inr": 15911.12
   },
   "2025-10": {
    "trades": 34,
    "sum_r_net": 18.085,
    "net_inr": 16995.26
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
  "clean": true,
  "checked": 2713,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 2713,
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
  "cuts": 721,
  "values_compared": 2369872,
  "engine_trades_compared": 26026
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
