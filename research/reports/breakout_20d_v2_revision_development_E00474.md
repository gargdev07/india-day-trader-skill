# breakout_20d@2: revision_development stage

Experiment E00474, 2026-12-13. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 14130 | yes |
| average net R | > 0.0 | -0.0515 | **no** |
| profit factor (net) | >= 1.1 | 0.883 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 14130,
 "win_rate": 0.4415,
 "avg_r": 0.0161,
 "avg_r_net": -0.0515,
 "sum_r_net": -728.36,
 "profit_factor": 0.883,
 "max_drawdown_r": 930.4,
 "net_inr": -708604.2,
 "costs_inr": 927472.28,
 "avg_hold_days": 4.6,
 "data_ended": 1,
 "by_year": {
  "2020": {
   "trades": 1682,
   "avg_r_net": 0.0604
  },
  "2021": {
   "trades": 2696,
   "avg_r_net": -0.0111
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
   "trades": 2612,
   "avg_r_net": -0.1321
  },
  "2025": {
   "trades": 1836,
   "avg_r_net": -0.1454
  }
 },
 "performance": {
  "trades": 14130,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -1.186,
  "sortino": -1.398,
  "recovery_factor": -0.783,
  "worst_trade_r": -3.7034,
  "tail_loss_5pct_r": -1.2441,
  "worst_month_r": -65.577,
  "round_trips_per_year": 2648.0,
  "turnover_inr_per_year": 125525388.0,
  "cost_to_gross_profit": 0.161,
  "cost_to_total_gross": 4.2376,
  "exposure": 0.9969,
  "avg_open_positions": 40.917,
  "max_consecutive_losses": 79,
  "positive_months": 0.3125,
  "monthly": {
   "2020-07": {
    "trades": 257,
    "sum_r_net": 15.891,
    "net_inr": 15597.63
   },
   "2020-08": {
    "trades": 347,
    "sum_r_net": 19.26,
    "net_inr": 20256.21
   },
   "2020-09": {
    "trades": 151,
    "sum_r_net": -37.477,
    "net_inr": -37039.97
   },
   "2020-10": {
    "trades": 190,
    "sum_r_net": -18.996,
    "net_inr": -18513.57
   },
   "2020-11": {
    "trades": 304,
    "sum_r_net": 84.755,
    "net_inr": 83580.97
   },
   "2020-12": {
    "trades": 366,
    "sum_r_net": 14.213,
    "net_inr": 14104.87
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
    "net_inr": -13466.96
   },
   "2021-04": {
    "trades": 161,
    "sum_r_net": 11.149,
    "net_inr": 11636.2
   },
   "2021-05": {
    "trades": 265,
    "sum_r_net": 30.702,
    "net_inr": 30513.71
   },
   "2021-06": {
    "trades": 314,
    "sum_r_net": 11.542,
    "net_inr": 11748.22
   },
   "2021-07": {
    "trades": 273,
    "sum_r_net": -4.952,
    "net_inr": -4637.23
   },
   "2021-08": {
    "trades": 194,
    "sum_r_net": -9.65,
    "net_inr": -10567.83
   },
   "2021-09": {
    "trades": 334,
    "sum_r_net": -16.832,
    "net_inr": -15683.84
   },
   "2021-10": {
    "trades": 246,
    "sum_r_net": -27.092,
    "net_inr": -26175.56
   },
   "2021-11": {
    "trades": 116,
    "sum_r_net": -19.854,
    "net_inr": -19654.03
   },
   "2021-12": {
    "trades": 87,
    "sum_r_net": -25.472,
    "net_inr": -24924.48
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
    "sum_r_net": -23.288,
    "net_inr": -21871.78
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
    "sum_r_net": 53.835,
    "net_inr": 50968.79
   },
   "2022-08": {
    "trades": 353,
    "sum_r_net": -10.289,
    "net_inr": -11385.8
   },
   "2022-09": {
    "trades": 236,
    "sum_r_net": -25.155,
    "net_inr": -24632.74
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
    "net_inr": -49989.3
   },
   "2023-01": {
    "trades": 131,
    "sum_r_net": -49.782,
    "net_inr": -48787.59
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
    "net_inr": 60825.46
   },
   "2023-06": {
    "trades": 351,
    "sum_r_net": 30.893,
    "net_inr": 30732.65
   },
   "2023-07": {
    "trades": 307,
    "sum_r_net": 3.492,
    "net_inr": 4277.28
   },
   "2023-08": {
    "trades": 254,
    "sum_r_net": -59.375,
    "net_inr": -57997.56
   },
   "2023-09": {
    "trades": 292,
    "sum_r_net": -21.299,
    "net_inr": -20996.75
   },
   "2023-10": {
    "trades": 136,
    "sum_r_net": -53.658,
    "net_inr": -52130.82
   },
   "2023-11": {
    "trades": 257,
    "sum_r_net": 44.955,
    "net_inr": 44340.45
   },
   "2023-12": {
    "trades": 411,
    "sum_r_net": 74.275,
    "net_inr": 72098.48
   },
   "2024-01": {
    "trades": 346,
    "sum_r_net": -13.257,
    "net_inr": -12726.91
   },
   "2024-02": {
    "trades": 273,
    "sum_r_net": -0.361,
    "net_inr": -1095.26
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
    "sum_r_net": -35.301,
    "net_inr": -37273.26
   },
   "2024-06": {
    "trades": 264,
    "sum_r_net": -65.577,
    "net_inr": -64599.97
   },
   "2024-07": {
    "trades": 289,
    "sum_r_net": 7.176,
    "net_inr": 7030.25
   },
   "2024-08": {
    "trades": 173,
    "sum_r_net": -24.435,
    "net_inr": -24104.75
   },
   "2024-09": {
    "trades": 266,
    "sum_r_net": -31.645,
    "net_inr": -30137.16
   },
   "2024-10": {
    "trades": 115,
    "sum_r_net": -50.906,
    "net_inr": -48564.9
   },
   "2024-11": {
    "trades": 87,
    "sum_r_net": -47.207,
    "net_inr": -44901.19
   },
   "2024-12": {
    "trades": 234,
    "sum_r_net": -22.827,
    "net_inr": -23562.93
   },
   "2025-01": {
    "trades": 98,
    "sum_r_net": -54.221,
    "net_inr": -51420.64
   },
   "2025-02": {
    "trades": 93,
    "sum_r_net": -54.39,
    "net_inr": -53108.15
   },
   "2025-03": {
    "trades": 162,
    "sum_r_net": 18.418,
    "net_inr": 17889.41
   },
   "2025-04": {
    "trades": 242,
    "sum_r_net": -40.414,
    "net_inr": -39982.22
   },
   "2025-05": {
    "trades": 225,
    "sum_r_net": -1.944,
    "net_inr": -2976.72
   },
   "2025-06": {
    "trades": 240,
    "sum_r_net": -49.855,
    "net_inr": -48238.55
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
    "net_inr": -15367.79
   },
   "2025-10": {
    "trades": 204,
    "sum_r_net": 1.691,
    "net_inr": 3040.32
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
  "checked": 14130,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 14130,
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
  "cuts": 732,
  "values_compared": 2262810,
  "engine_trades_compared": 149658
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
