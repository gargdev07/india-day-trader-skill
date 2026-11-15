# reclaim_ma20@2: development stage

Experiment E00269, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 12263 | yes |
| average net R | > 0.0 | -0.0336 | **no** |
| profit factor (net) | >= 1.1 | 0.918 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 4 | **no** |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 12263,
 "win_rate": 0.4524,
 "avg_r": 0.0433,
 "avg_r_net": -0.0336,
 "sum_r_net": -412.04,
 "profit_factor": 0.918,
 "max_drawdown_r": 611.57,
 "net_inr": -231031.15,
 "costs_inr": 812002.61,
 "avg_hold_days": 5.0,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 1206,
   "avg_r_net": 0.0802
  },
  "2021": {
   "trades": 2293,
   "avg_r_net": -0.0272
  },
  "2022": {
   "trades": 2195,
   "avg_r_net": -0.0895
  },
  "2023": {
   "trades": 2207,
   "avg_r_net": 0.04
  },
  "2024": {
   "trades": 2329,
   "avg_r_net": -0.0461
  },
  "2025": {
   "trades": 2033,
   "avg_r_net": -0.1135
  }
 },
 "performance": {
  "trades": 12263,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.513,
  "sortino": -0.634,
  "recovery_factor": -0.674,
  "worst_trade_r": -5.0501,
  "tail_loss_5pct_r": -1.35,
  "worst_month_r": -115.612,
  "round_trips_per_year": 2298.1,
  "turnover_inr_per_year": 108776455.0,
  "cost_to_gross_profit": 0.1664,
  "cost_to_total_gross": 1.3977,
  "exposure": 0.9995,
  "avg_open_positions": 37.545,
  "max_consecutive_losses": 47,
  "positive_months": 0.4844,
  "monthly": {
   "2020-07": {
    "trades": 182,
    "sum_r_net": -25.969,
    "net_inr": -20340.68
   },
   "2020-08": {
    "trades": 212,
    "sum_r_net": 14.518,
    "net_inr": 19200.97
   },
   "2020-09": {
    "trades": 172,
    "sum_r_net": -27.685,
    "net_inr": -25098.08
   },
   "2020-10": {
    "trades": 232,
    "sum_r_net": 7.495,
    "net_inr": 8699.94
   },
   "2020-11": {
    "trades": 206,
    "sum_r_net": 76.84,
    "net_inr": 76599.89
   },
   "2020-12": {
    "trades": 156,
    "sum_r_net": 41.667,
    "net_inr": 41555.79
   },
   "2021-01": {
    "trades": 159,
    "sum_r_net": -23.328,
    "net_inr": -19804.87
   },
   "2021-02": {
    "trades": 200,
    "sum_r_net": 41.709,
    "net_inr": 41949.58
   },
   "2021-03": {
    "trades": 192,
    "sum_r_net": -29.219,
    "net_inr": -26242.82
   },
   "2021-04": {
    "trades": 193,
    "sum_r_net": -24.458,
    "net_inr": -21705.64
   },
   "2021-05": {
    "trades": 199,
    "sum_r_net": 23.794,
    "net_inr": 25557.65
   },
   "2021-06": {
    "trades": 142,
    "sum_r_net": 10.797,
    "net_inr": 13149.9
   },
   "2021-07": {
    "trades": 216,
    "sum_r_net": 13.677,
    "net_inr": 14298.71
   },
   "2021-08": {
    "trades": 172,
    "sum_r_net": 3.166,
    "net_inr": 3056.97
   },
   "2021-09": {
    "trades": 203,
    "sum_r_net": 25.948,
    "net_inr": 26872.14
   },
   "2021-10": {
    "trades": 163,
    "sum_r_net": -22.393,
    "net_inr": -19799.78
   },
   "2021-11": {
    "trades": 217,
    "sum_r_net": -47.287,
    "net_inr": -44838.15
   },
   "2021-12": {
    "trades": 223,
    "sum_r_net": -50.672,
    "net_inr": -46385.57
   },
   "2022-01": {
    "trades": 184,
    "sum_r_net": 57.972,
    "net_inr": 57728.49
   },
   "2022-02": {
    "trades": 179,
    "sum_r_net": -96.306,
    "net_inr": -91451.27
   },
   "2022-03": {
    "trades": 243,
    "sum_r_net": 5.769,
    "net_inr": 5944.53
   },
   "2022-04": {
    "trades": 132,
    "sum_r_net": 22.729,
    "net_inr": 23257.57
   },
   "2022-05": {
    "trades": 120,
    "sum_r_net": -45.037,
    "net_inr": -41845.7
   },
   "2022-06": {
    "trades": 223,
    "sum_r_net": -74.151,
    "net_inr": -67465.88
   },
   "2022-07": {
    "trades": 226,
    "sum_r_net": 48.013,
    "net_inr": 48546.91
   },
   "2022-08": {
    "trades": 138,
    "sum_r_net": 33.765,
    "net_inr": 35889.7
   },
   "2022-09": {
    "trades": 181,
    "sum_r_net": -60.377,
    "net_inr": -52732.05
   },
   "2022-10": {
    "trades": 219,
    "sum_r_net": -5.439,
    "net_inr": -790.23
   },
   "2022-11": {
    "trades": 162,
    "sum_r_net": -4.725,
    "net_inr": -1533.85
   },
   "2022-12": {
    "trades": 193,
    "sum_r_net": -57.437,
    "net_inr": -44551.68
   },
   "2023-01": {
    "trades": 234,
    "sum_r_net": -27.243,
    "net_inr": -29440.08
   },
   "2023-02": {
    "trades": 166,
    "sum_r_net": -39.293,
    "net_inr": -40635.86
   },
   "2023-03": {
    "trades": 194,
    "sum_r_net": -64.314,
    "net_inr": -62631.56
   },
   "2023-04": {
    "trades": 195,
    "sum_r_net": 21.429,
    "net_inr": 21160.67
   },
   "2023-05": {
    "trades": 150,
    "sum_r_net": 60.991,
    "net_inr": 52632.44
   },
   "2023-06": {
    "trades": 152,
    "sum_r_net": 40.424,
    "net_inr": 39343.63
   },
   "2023-07": {
    "trades": 189,
    "sum_r_net": 20.483,
    "net_inr": 20253.55
   },
   "2023-08": {
    "trades": 195,
    "sum_r_net": -23.091,
    "net_inr": -22702.69
   },
   "2023-09": {
    "trades": 188,
    "sum_r_net": 30.94,
    "net_inr": 31720.13
   },
   "2023-10": {
    "trades": 216,
    "sum_r_net": -55.257,
    "net_inr": -52235.38
   },
   "2023-11": {
    "trades": 222,
    "sum_r_net": 65.6,
    "net_inr": 65593.01
   },
   "2023-12": {
    "trades": 120,
    "sum_r_net": 51.679,
    "net_inr": 52423.07
   },
   "2024-01": {
    "trades": 162,
    "sum_r_net": -0.313,
    "net_inr": 3209.19
   },
   "2024-02": {
    "trades": 215,
    "sum_r_net": -1.469,
    "net_inr": 2283.36
   },
   "2024-03": {
    "trades": 155,
    "sum_r_net": -42.267,
    "net_inr": -40745.47
   },
   "2024-04": {
    "trades": 240,
    "sum_r_net": 83.283,
    "net_inr": 84242.56
   },
   "2024-05": {
    "trades": 233,
    "sum_r_net": 8.186,
    "net_inr": 10064.91
   },
   "2024-06": {
    "trades": 240,
    "sum_r_net": 12.571,
    "net_inr": 12307.33
   },
   "2024-07": {
    "trades": 167,
    "sum_r_net": -12.273,
    "net_inr": -8491.69
   },
   "2024-08": {
    "trades": 229,
    "sum_r_net": -42.031,
    "net_inr": -36694.52
   },
   "2024-09": {
    "trades": 184,
    "sum_r_net": -16.081,
    "net_inr": -13535.41
   },
   "2024-10": {
    "trades": 164,
    "sum_r_net": -50.892,
    "net_inr": -46249.21
   },
   "2024-11": {
    "trades": 183,
    "sum_r_net": -46.321,
    "net_inr": -41046.05
   },
   "2024-12": {
    "trades": 170,
    "sum_r_net": 15.185,
    "net_inr": 18471.72
   },
   "2025-01": {
    "trades": 181,
    "sum_r_net": -81.153,
    "net_inr": -74561.05
   },
   "2025-02": {
    "trades": 243,
    "sum_r_net": -115.612,
    "net_inr": -108304.93
   },
   "2025-03": {
    "trades": 216,
    "sum_r_net": 25.088,
    "net_inr": 27065.2
   },
   "2025-04": {
    "trades": 196,
    "sum_r_net": 24.79,
    "net_inr": 29356.94
   },
   "2025-05": {
    "trades": 194,
    "sum_r_net": 6.141,
    "net_inr": 14596.34
   },
   "2025-06": {
    "trades": 189,
    "sum_r_net": -9.053,
    "net_inr": -4416.84
   },
   "2025-07": {
    "trades": 216,
    "sum_r_net": -64.41,
    "net_inr": -57864.66
   },
   "2025-08": {
    "trades": 216,
    "sum_r_net": -62.125,
    "net_inr": -53517.99
   },
   "2025-09": {
    "trades": 199,
    "sum_r_net": 19.006,
    "net_inr": 27664.56
   },
   "2025-10": {
    "trades": 211,
    "sum_r_net": 21.979,
    "net_inr": 31931.14
   }
  }
 },
 "skipped_entries": {
  "total": 127,
  "by_reason": {
   "below 1 share by risk or capital": 127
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
  "checked": 12263,
  "problems_total": 4,
  "by_problem": {
   "order larger than 1 % of the day's volume": 4
  },
  "shown": [
   {
    "symbol": "GOLDBETA",
    "entry_date": "2020-09-16",
    "problem": "order larger than 1 % of the day's volume",
    "side": "entry",
    "shares": 1026,
    "volume": 51400
   },
   {
    "symbol": "GOLDBETA",
    "entry_date": "2020-10-19",
    "problem": "order larger than 1 % of the day's volume",
    "side": "entry",
    "shares": 1064,
    "volume": 82300
   },
   {
    "symbol": "GOLDBETA",
    "entry_date": "2020-11-03",
    "problem": "order larger than 1 % of the day's volume",
    "side": "entry",
    "shares": 631,
    "volume": 55500
   },
   {
    "symbol": "GOLDBETA",
    "entry_date": "2020-12-21",
    "problem": "order larger than 1 % of the day's volume",
    "side": "exit",
    "shares": 1322,
    "volume": 115800
   }
  ]
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 12263,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "reclaim_ma20@2",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 786,
  "values_compared": 2586050,
  "engine_trades_compared": 125204
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
