# volatility_expansion@1: revision_development stage

Experiment E00266, 2026-11-11. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 10540 | yes |
| average net R | > 0.0 | -0.041 | **no** |
| profit factor (net) | >= 1.1 | 0.923 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 5 | **no** |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 10540,
 "win_rate": 0.4259,
 "avg_r": 0.0453,
 "avg_r_net": -0.041,
 "sum_r_net": -432.28,
 "profit_factor": 0.923,
 "max_drawdown_r": 623.73,
 "net_inr": -413503.83,
 "costs_inr": 888952.17,
 "avg_hold_days": 3.9,
 "data_ended": 1,
 "by_year": {
  "2020": {
   "trades": 1080,
   "avg_r_net": 0.0397
  },
  "2021": {
   "trades": 1974,
   "avg_r_net": -0.071
  },
  "2022": {
   "trades": 1909,
   "avg_r_net": -0.1268
  },
  "2023": {
   "trades": 2039,
   "avg_r_net": -0.0213
  },
  "2024": {
   "trades": 1899,
   "avg_r_net": 0.02
  },
  "2025": {
   "trades": 1639,
   "avg_r_net": -0.0533
  }
 },
 "performance": {
  "trades": 10540,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.538,
  "sortino": -0.681,
  "recovery_factor": -0.693,
  "worst_trade_r": -5.8967,
  "tail_loss_5pct_r": -1.3724,
  "worst_month_r": -94.373,
  "round_trips_per_year": 1975.2,
  "turnover_inr_per_year": 133931693.0,
  "cost_to_gross_profit": 0.1625,
  "cost_to_total_gross": 1.8697,
  "exposure": 0.9785,
  "avg_open_positions": 26.709,
  "max_consecutive_losses": 43,
  "positive_months": 0.4375,
  "monthly": {
   "2020-07": {
    "trades": 187,
    "sum_r_net": -6.186,
    "net_inr": -5100.54
   },
   "2020-08": {
    "trades": 187,
    "sum_r_net": 16.106,
    "net_inr": 17613.56
   },
   "2020-09": {
    "trades": 114,
    "sum_r_net": -27.55,
    "net_inr": -26670.28
   },
   "2020-10": {
    "trades": 190,
    "sum_r_net": -1.006,
    "net_inr": -350.09
   },
   "2020-11": {
    "trades": 212,
    "sum_r_net": 47.385,
    "net_inr": 46249.49
   },
   "2020-12": {
    "trades": 134,
    "sum_r_net": -20.26,
    "net_inr": -19552.78
   },
   "2021-01": {
    "trades": 194,
    "sum_r_net": 50.938,
    "net_inr": 50576.33
   },
   "2021-02": {
    "trades": 151,
    "sum_r_net": -19.872,
    "net_inr": -19581.06
   },
   "2021-03": {
    "trades": 141,
    "sum_r_net": -11.586,
    "net_inr": -10949.23
   },
   "2021-04": {
    "trades": 149,
    "sum_r_net": -43.869,
    "net_inr": -43559.59
   },
   "2021-05": {
    "trades": 206,
    "sum_r_net": 14.859,
    "net_inr": 16076.31
   },
   "2021-06": {
    "trades": 151,
    "sum_r_net": 17.187,
    "net_inr": 17509.82
   },
   "2021-07": {
    "trades": 173,
    "sum_r_net": -23.543,
    "net_inr": -23774.07
   },
   "2021-08": {
    "trades": 115,
    "sum_r_net": -48.166,
    "net_inr": -47343.23
   },
   "2021-09": {
    "trades": 209,
    "sum_r_net": 9.362,
    "net_inr": 10286.54
   },
   "2021-10": {
    "trades": 146,
    "sum_r_net": -8.491,
    "net_inr": -8033.99
   },
   "2021-11": {
    "trades": 163,
    "sum_r_net": -17.986,
    "net_inr": -18424.06
   },
   "2021-12": {
    "trades": 173,
    "sum_r_net": -56.027,
    "net_inr": -54515.62
   },
   "2022-01": {
    "trades": 140,
    "sum_r_net": 44.4,
    "net_inr": 43902.58
   },
   "2022-02": {
    "trades": 131,
    "sum_r_net": -90.049,
    "net_inr": -87512.56
   },
   "2022-03": {
    "trades": 181,
    "sum_r_net": 17.422,
    "net_inr": 16618.05
   },
   "2022-04": {
    "trades": 148,
    "sum_r_net": 17.499,
    "net_inr": 18068.44
   },
   "2022-05": {
    "trades": 149,
    "sum_r_net": -87.296,
    "net_inr": -85446.02
   },
   "2022-06": {
    "trades": 151,
    "sum_r_net": -71.354,
    "net_inr": -69607.76
   },
   "2022-07": {
    "trades": 225,
    "sum_r_net": 30.524,
    "net_inr": 29437.04
   },
   "2022-08": {
    "trades": 171,
    "sum_r_net": -9.338,
    "net_inr": -9111.87
   },
   "2022-09": {
    "trades": 140,
    "sum_r_net": 7.351,
    "net_inr": 7685.7
   },
   "2022-10": {
    "trades": 191,
    "sum_r_net": -25.087,
    "net_inr": -25211.09
   },
   "2022-11": {
    "trades": 157,
    "sum_r_net": 16.712,
    "net_inr": 17067.9
   },
   "2022-12": {
    "trades": 132,
    "sum_r_net": -46.719,
    "net_inr": -46134.31
   },
   "2023-01": {
    "trades": 183,
    "sum_r_net": -81.284,
    "net_inr": -81172.33
   },
   "2023-02": {
    "trades": 131,
    "sum_r_net": -49.065,
    "net_inr": -48353.9
   },
   "2023-03": {
    "trades": 158,
    "sum_r_net": -58.497,
    "net_inr": -57398.11
   },
   "2023-04": {
    "trades": 163,
    "sum_r_net": 59.49,
    "net_inr": 58831.69
   },
   "2023-05": {
    "trades": 203,
    "sum_r_net": 68.083,
    "net_inr": 66831.76
   },
   "2023-06": {
    "trades": 181,
    "sum_r_net": -5.104,
    "net_inr": -5285.99
   },
   "2023-07": {
    "trades": 180,
    "sum_r_net": 19.602,
    "net_inr": 19706.03
   },
   "2023-08": {
    "trades": 183,
    "sum_r_net": -48.133,
    "net_inr": -48117.93
   },
   "2023-09": {
    "trades": 145,
    "sum_r_net": -33.853,
    "net_inr": -33686.6
   },
   "2023-10": {
    "trades": 136,
    "sum_r_net": -47.495,
    "net_inr": -47063.83
   },
   "2023-11": {
    "trades": 207,
    "sum_r_net": 66.962,
    "net_inr": 66258.08
   },
   "2023-12": {
    "trades": 150,
    "sum_r_net": 34.862,
    "net_inr": 33981.87
   },
   "2024-01": {
    "trades": 197,
    "sum_r_net": -16.167,
    "net_inr": -15290.24
   },
   "2024-02": {
    "trades": 180,
    "sum_r_net": -18.37,
    "net_inr": -17482.13
   },
   "2024-03": {
    "trades": 104,
    "sum_r_net": -18.394,
    "net_inr": -18186.76
   },
   "2024-04": {
    "trades": 211,
    "sum_r_net": 96.209,
    "net_inr": 93975.84
   },
   "2024-05": {
    "trades": 216,
    "sum_r_net": 71.0,
    "net_inr": 70775.84
   },
   "2024-06": {
    "trades": 138,
    "sum_r_net": 12.77,
    "net_inr": 11228.18
   },
   "2024-07": {
    "trades": 135,
    "sum_r_net": 7.752,
    "net_inr": 7686.47
   },
   "2024-08": {
    "trades": 217,
    "sum_r_net": -51.743,
    "net_inr": -49852.66
   },
   "2024-09": {
    "trades": 127,
    "sum_r_net": 8.173,
    "net_inr": 8250.19
   },
   "2024-10": {
    "trades": 110,
    "sum_r_net": -71.33,
    "net_inr": -69027.71
   },
   "2024-11": {
    "trades": 121,
    "sum_r_net": 7.871,
    "net_inr": 7508.2
   },
   "2024-12": {
    "trades": 184,
    "sum_r_net": 16.897,
    "net_inr": 17410.85
   },
   "2025-01": {
    "trades": 163,
    "sum_r_net": -57.259,
    "net_inr": -56923.08
   },
   "2025-02": {
    "trades": 175,
    "sum_r_net": -94.373,
    "net_inr": -92235.42
   },
   "2025-03": {
    "trades": 161,
    "sum_r_net": 75.075,
    "net_inr": 73149.06
   },
   "2025-04": {
    "trades": 187,
    "sum_r_net": 40.453,
    "net_inr": 39371.57
   },
   "2025-05": {
    "trades": 176,
    "sum_r_net": 9.028,
    "net_inr": 9621.85
   },
   "2025-06": {
    "trades": 150,
    "sum_r_net": -11.941,
    "net_inr": -11846.58
   },
   "2025-07": {
    "trades": 179,
    "sum_r_net": -50.74,
    "net_inr": -49986.9
   },
   "2025-08": {
    "trades": 131,
    "sum_r_net": -2.394,
    "net_inr": -2343.73
   },
   "2025-09": {
    "trades": 162,
    "sum_r_net": 20.331,
    "net_inr": 21431.26
   },
   "2025-10": {
    "trades": 185,
    "sum_r_net": -6.056,
    "net_inr": -5482.28
   }
  }
 },
 "skipped_entries": {
  "total": 67,
  "by_reason": {
   "below 1 share by risk or capital": 67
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
  "checked": 10540,
  "problems_total": 5,
  "by_problem": {
   "order larger than 1 % of the day's volume": 5
  },
  "shown": [
   {
    "symbol": "GOLDBETA",
    "entry_date": "2020-07-09",
    "problem": "order larger than 1 % of the day's volume",
    "side": "entry",
    "shares": 1402,
    "volume": 130400
   },
   {
    "symbol": "GOLDBETA",
    "entry_date": "2020-07-09",
    "problem": "order larger than 1 % of the day's volume",
    "side": "exit",
    "shares": 1393,
    "volume": 92900
   },
   {
    "symbol": "GOLDBETA",
    "entry_date": "2020-10-01",
    "problem": "order larger than 1 % of the day's volume",
    "side": "entry",
    "shares": 1163,
    "volume": 56200
   },
   {
    "symbol": "GOLDBETA",
    "entry_date": "2020-10-01",
    "problem": "order larger than 1 % of the day's volume",
    "side": "exit",
    "shares": 1064,
    "volume": 98200
   },
   {
    "symbol": "GOLDBETA",
    "entry_date": "2020-11-03",
    "problem": "order larger than 1 % of the day's volume",
    "side": "entry",
    "shares": 939,
    "volume": 55500
   }
  ]
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 10540,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "volatility_expansion@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 797,
  "values_compared": 2594996,
  "engine_trades_compared": 108818
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
