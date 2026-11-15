# breakout_20d@2: revision_development stage

Experiment E00275, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 14128 | yes |
| average net R | > 0.0 | -0.0515 | **no** |
| profit factor (net) | >= 1.1 | 0.883 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 14128,
 "win_rate": 0.4415,
 "avg_r": 0.0162,
 "avg_r_net": -0.0515,
 "sum_r_net": -726.9,
 "profit_factor": 0.883,
 "max_drawdown_r": 928.78,
 "net_inr": -707154.43,
 "costs_inr": 927305.82,
 "avg_hold_days": 4.6,
 "data_ended": 1,
 "by_year": {
  "2020": {
   "trades": 1682,
   "avg_r_net": 0.0604
  },
  "2021": {
   "trades": 2696,
   "avg_r_net": -0.0112
  },
  "2022": {
   "trades": 2301,
   "avg_r_net": -0.085
  },
  "2023": {
   "trades": 3003,
   "avg_r_net": 0.0026
  },
  "2024": {
   "trades": 2610,
   "avg_r_net": -0.1315
  },
  "2025": {
   "trades": 1836,
   "avg_r_net": -0.1456
  }
 },
 "performance": {
  "trades": 14128,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -1.185,
  "sortino": -1.397,
  "recovery_factor": -0.783,
  "worst_trade_r": -3.7034,
  "tail_loss_5pct_r": -1.2441,
  "worst_month_r": -65.577,
  "round_trips_per_year": 2647.6,
  "turnover_inr_per_year": 125502457.0,
  "cost_to_gross_profit": 0.161,
  "cost_to_total_gross": 4.2121,
  "exposure": 0.9969,
  "avg_open_positions": 40.912,
  "max_consecutive_losses": 79,
  "positive_months": 0.3125,
  "monthly": {
   "2020-07": {
    "trades": 257,
    "sum_r_net": 15.892,
    "net_inr": 15548.02
   },
   "2020-08": {
    "trades": 347,
    "sum_r_net": 19.26,
    "net_inr": 20256.25
   },
   "2020-09": {
    "trades": 151,
    "sum_r_net": -37.477,
    "net_inr": -37056.11
   },
   "2020-10": {
    "trades": 190,
    "sum_r_net": -18.997,
    "net_inr": -18506.35
   },
   "2020-11": {
    "trades": 304,
    "sum_r_net": 84.756,
    "net_inr": 83582.53
   },
   "2020-12": {
    "trades": 366,
    "sum_r_net": 14.215,
    "net_inr": 14085.24
   },
   "2021-01": {
    "trades": 319,
    "sum_r_net": 7.805,
    "net_inr": 6932.28
   },
   "2021-02": {
    "trades": 220,
    "sum_r_net": 42.106,
    "net_inr": 41495.7
   },
   "2021-03": {
    "trades": 181,
    "sum_r_net": -14.256,
    "net_inr": -13467.18
   },
   "2021-04": {
    "trades": 161,
    "sum_r_net": 11.15,
    "net_inr": 11636.41
   },
   "2021-05": {
    "trades": 265,
    "sum_r_net": 30.702,
    "net_inr": 30513.71
   },
   "2021-06": {
    "trades": 314,
    "sum_r_net": 11.541,
    "net_inr": 11736.4
   },
   "2021-07": {
    "trades": 273,
    "sum_r_net": -4.953,
    "net_inr": -4642.85
   },
   "2021-08": {
    "trades": 194,
    "sum_r_net": -9.651,
    "net_inr": -10644.72
   },
   "2021-09": {
    "trades": 334,
    "sum_r_net": -16.832,
    "net_inr": -15683.84
   },
   "2021-10": {
    "trades": 246,
    "sum_r_net": -27.093,
    "net_inr": -26135.34
   },
   "2021-11": {
    "trades": 116,
    "sum_r_net": -19.855,
    "net_inr": -19629.96
   },
   "2021-12": {
    "trades": 87,
    "sum_r_net": -25.473,
    "net_inr": -24989.46
   },
   "2022-01": {
    "trades": 265,
    "sum_r_net": -2.285,
    "net_inr": -1487.24
   },
   "2022-02": {
    "trades": 83,
    "sum_r_net": -38.458,
    "net_inr": -36249.84
   },
   "2022-03": {
    "trades": 160,
    "sum_r_net": -23.289,
    "net_inr": -21855.92
   },
   "2022-04": {
    "trades": 280,
    "sum_r_net": -2.483,
    "net_inr": -2220.98
   },
   "2022-05": {
    "trades": 52,
    "sum_r_net": -23.808,
    "net_inr": -22934.84
   },
   "2022-06": {
    "trades": 82,
    "sum_r_net": -30.552,
    "net_inr": -29645.12
   },
   "2022-07": {
    "trades": 297,
    "sum_r_net": 53.834,
    "net_inr": 50978.91
   },
   "2022-08": {
    "trades": 353,
    "sum_r_net": -10.29,
    "net_inr": -11399.9
   },
   "2022-09": {
    "trades": 236,
    "sum_r_net": -25.155,
    "net_inr": -24632.95
   },
   "2022-10": {
    "trades": 95,
    "sum_r_net": -14.209,
    "net_inr": -13770.88
   },
   "2022-11": {
    "trades": 232,
    "sum_r_net": -15.124,
    "net_inr": -14405.54
   },
   "2022-12": {
    "trades": 205,
    "sum_r_net": -51.056,
    "net_inr": -49972.23
   },
   "2023-01": {
    "trades": 131,
    "sum_r_net": -49.782,
    "net_inr": -48786.93
   },
   "2023-02": {
    "trades": 117,
    "sum_r_net": -30.897,
    "net_inr": -30073.37
   },
   "2023-03": {
    "trades": 106,
    "sum_r_net": -30.922,
    "net_inr": -30720.68
   },
   "2023-04": {
    "trades": 191,
    "sum_r_net": 15.498,
    "net_inr": 15663.3
   },
   "2023-05": {
    "trades": 380,
    "sum_r_net": 62.201,
    "net_inr": 60805.63
   },
   "2023-06": {
    "trades": 351,
    "sum_r_net": 30.892,
    "net_inr": 30752.51
   },
   "2023-07": {
    "trades": 307,
    "sum_r_net": 3.492,
    "net_inr": 4299.58
   },
   "2023-08": {
    "trades": 254,
    "sum_r_net": -59.375,
    "net_inr": -57997.56
   },
   "2023-09": {
    "trades": 292,
    "sum_r_net": -21.299,
    "net_inr": -21011.76
   },
   "2023-10": {
    "trades": 136,
    "sum_r_net": -53.658,
    "net_inr": -52130.82
   },
   "2023-11": {
    "trades": 257,
    "sum_r_net": 44.955,
    "net_inr": 44342.81
   },
   "2023-12": {
    "trades": 411,
    "sum_r_net": 74.274,
    "net_inr": 72097.46
   },
   "2024-01": {
    "trades": 346,
    "sum_r_net": -13.257,
    "net_inr": -12752.43
   },
   "2024-02": {
    "trades": 273,
    "sum_r_net": -0.36,
    "net_inr": -1095.1
   },
   "2024-03": {
    "trades": 121,
    "sum_r_net": -45.182,
    "net_inr": -44904.94
   },
   "2024-04": {
    "trades": 243,
    "sum_r_net": 2.669,
    "net_inr": 2648.08
   },
   "2024-05": {
    "trades": 266,
    "sum_r_net": -35.302,
    "net_inr": -37273.5
   },
   "2024-06": {
    "trades": 264,
    "sum_r_net": -65.577,
    "net_inr": -64609.9
   },
   "2024-07": {
    "trades": 289,
    "sum_r_net": 7.176,
    "net_inr": 7030.25
   },
   "2024-08": {
    "trades": 173,
    "sum_r_net": -24.436,
    "net_inr": -24083.47
   },
   "2024-09": {
    "trades": 266,
    "sum_r_net": -31.645,
    "net_inr": -30108.58
   },
   "2024-10": {
    "trades": 115,
    "sum_r_net": -50.907,
    "net_inr": -48499.98
   },
   "2024-11": {
    "trades": 87,
    "sum_r_net": -47.207,
    "net_inr": -44874.88
   },
   "2024-12": {
    "trades": 233,
    "sum_r_net": -21.772,
    "net_inr": -22498.54
   },
   "2025-01": {
    "trades": 97,
    "sum_r_net": -53.522,
    "net_inr": -50729.02
   },
   "2025-02": {
    "trades": 93,
    "sum_r_net": -54.39,
    "net_inr": -53108.15
   },
   "2025-03": {
    "trades": 163,
    "sum_r_net": 18.299,
    "net_inr": 17779.11
   },
   "2025-04": {
    "trades": 242,
    "sum_r_net": -40.414,
    "net_inr": -39982.22
   },
   "2025-05": {
    "trades": 225,
    "sum_r_net": -1.945,
    "net_inr": -2987.39
   },
   "2025-06": {
    "trades": 240,
    "sum_r_net": -49.855,
    "net_inr": -48238.33
   },
   "2025-07": {
    "trades": 218,
    "sum_r_net": -54.766,
    "net_inr": -53866.9
   },
   "2025-08": {
    "trades": 114,
    "sum_r_net": -17.009,
    "net_inr": -17187.92
   },
   "2025-09": {
    "trades": 259,
    "sum_r_net": -14.372,
    "net_inr": -15367.84
   },
   "2025-10": {
    "trades": 203,
    "sum_r_net": 1.53,
    "net_inr": 2882.85
   }
  }
 },
 "skipped_entries": {
  "total": 329,
  "by_reason": {
   "below 1 share by risk or capital": 329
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
  "checked": 14128,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 14128,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "breakout_20d@2",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 790,
  "values_compared": 2486414,
  "engine_trades_compared": 149648
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
