# reclaim_ma20@2: revision_development stage

Experiment E00461, 2026-12-12. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 12163 | yes |
| average net R | > 0.0 | -0.0166 | **no** |
| profit factor (net) | >= 1.1 | 0.958 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 12163,
 "win_rate": 0.458,
 "avg_r": 0.0498,
 "avg_r_net": -0.0166,
 "sum_r_net": -202.33,
 "profit_factor": 0.958,
 "max_drawdown_r": 474.22,
 "net_inr": -191358.79,
 "costs_inr": 785842.08,
 "avg_hold_days": 5.0,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 1198,
   "avg_r_net": 0.1059
  },
  "2021": {
   "trades": 2276,
   "avg_r_net": -0.0143
  },
  "2022": {
   "trades": 2175,
   "avg_r_net": -0.0684
  },
  "2023": {
   "trades": 2180,
   "avg_r_net": 0.0346
  },
  "2024": {
   "trades": 2308,
   "avg_r_net": -0.0271
  },
  "2025": {
   "trades": 2026,
   "avg_r_net": -0.0794
  }
 },
 "performance": {
  "trades": 12163,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.257,
  "sortino": -0.334,
  "recovery_factor": -0.427,
  "worst_trade_r": -4.0893,
  "tail_loss_5pct_r": -1.2094,
  "worst_month_r": -115.396,
  "round_trips_per_year": 2279.4,
  "turnover_inr_per_year": 104130758.0,
  "cost_to_gross_profit": 0.1608,
  "cost_to_total_gross": 1.3219,
  "exposure": 0.9995,
  "avg_open_positions": 37.306,
  "max_consecutive_losses": 46,
  "positive_months": 0.5156,
  "monthly": {
   "2020-07": {
    "trades": 181,
    "sum_r_net": -20.177,
    "net_inr": -19769.09
   },
   "2020-08": {
    "trades": 207,
    "sum_r_net": 24.066,
    "net_inr": 23722.99
   },
   "2020-09": {
    "trades": 172,
    "sum_r_net": -22.145,
    "net_inr": -21632.15
   },
   "2020-10": {
    "trades": 232,
    "sum_r_net": 11.886,
    "net_inr": 11809.48
   },
   "2020-11": {
    "trades": 203,
    "sum_r_net": 80.375,
    "net_inr": 78530.66
   },
   "2020-12": {
    "trades": 158,
    "sum_r_net": 41.721,
    "net_inr": 41042.43
   },
   "2021-01": {
    "trades": 161,
    "sum_r_net": -19.358,
    "net_inr": -18517.99
   },
   "2021-02": {
    "trades": 200,
    "sum_r_net": 42.442,
    "net_inr": 41816.4
   },
   "2021-03": {
    "trades": 192,
    "sum_r_net": -28.358,
    "net_inr": -27183.23
   },
   "2021-04": {
    "trades": 192,
    "sum_r_net": -23.266,
    "net_inr": -22515.12
   },
   "2021-05": {
    "trades": 197,
    "sum_r_net": 26.239,
    "net_inr": 26120.76
   },
   "2021-06": {
    "trades": 140,
    "sum_r_net": 15.677,
    "net_inr": 14535.51
   },
   "2021-07": {
    "trades": 213,
    "sum_r_net": 16.581,
    "net_inr": 15193.05
   },
   "2021-08": {
    "trades": 170,
    "sum_r_net": 4.618,
    "net_inr": 3710.76
   },
   "2021-09": {
    "trades": 199,
    "sum_r_net": 29.697,
    "net_inr": 28377.41
   },
   "2021-10": {
    "trades": 161,
    "sum_r_net": -20.489,
    "net_inr": -19952.42
   },
   "2021-11": {
    "trades": 216,
    "sum_r_net": -42.303,
    "net_inr": -41880.36
   },
   "2021-12": {
    "trades": 220,
    "sum_r_net": -48.553,
    "net_inr": -45859.96
   },
   "2022-01": {
    "trades": 182,
    "sum_r_net": 59.8,
    "net_inr": 58356.59
   },
   "2022-02": {
    "trades": 178,
    "sum_r_net": -95.109,
    "net_inr": -91504.21
   },
   "2022-03": {
    "trades": 241,
    "sum_r_net": 8.948,
    "net_inr": 8374.89
   },
   "2022-04": {
    "trades": 131,
    "sum_r_net": 25.437,
    "net_inr": 24979.54
   },
   "2022-05": {
    "trades": 117,
    "sum_r_net": -41.74,
    "net_inr": -40872.98
   },
   "2022-06": {
    "trades": 219,
    "sum_r_net": -67.916,
    "net_inr": -65397.7
   },
   "2022-07": {
    "trades": 226,
    "sum_r_net": 50.206,
    "net_inr": 49006.09
   },
   "2022-08": {
    "trades": 136,
    "sum_r_net": 36.805,
    "net_inr": 36117.02
   },
   "2022-09": {
    "trades": 176,
    "sum_r_net": -51.754,
    "net_inr": -50294.62
   },
   "2022-10": {
    "trades": 218,
    "sum_r_net": -0.856,
    "net_inr": -431.71
   },
   "2022-11": {
    "trades": 164,
    "sum_r_net": -4.093,
    "net_inr": -3962.32
   },
   "2022-12": {
    "trades": 191,
    "sum_r_net": -46.988,
    "net_inr": -45045.98
   },
   "2023-01": {
    "trades": 235,
    "sum_r_net": -32.952,
    "net_inr": -32440.95
   },
   "2023-02": {
    "trades": 165,
    "sum_r_net": -43.937,
    "net_inr": -43626.32
   },
   "2023-03": {
    "trades": 191,
    "sum_r_net": -59.789,
    "net_inr": -58730.0
   },
   "2023-04": {
    "trades": 192,
    "sum_r_net": 22.641,
    "net_inr": 22475.7
   },
   "2023-05": {
    "trades": 146,
    "sum_r_net": 48.213,
    "net_inr": 47329.86
   },
   "2023-06": {
    "trades": 149,
    "sum_r_net": 36.792,
    "net_inr": 36076.51
   },
   "2023-07": {
    "trades": 189,
    "sum_r_net": 15.917,
    "net_inr": 15743.62
   },
   "2023-08": {
    "trades": 192,
    "sum_r_net": -23.65,
    "net_inr": -23255.4
   },
   "2023-09": {
    "trades": 187,
    "sum_r_net": 35.617,
    "net_inr": 35394.93
   },
   "2023-10": {
    "trades": 213,
    "sum_r_net": -51.862,
    "net_inr": -50807.58
   },
   "2023-11": {
    "trades": 218,
    "sum_r_net": 67.464,
    "net_inr": 66145.26
   },
   "2023-12": {
    "trades": 118,
    "sum_r_net": 53.956,
    "net_inr": 53421.84
   },
   "2024-01": {
    "trades": 162,
    "sum_r_net": 1.235,
    "net_inr": 1950.31
   },
   "2024-02": {
    "trades": 214,
    "sum_r_net": 3.405,
    "net_inr": 3158.74
   },
   "2024-03": {
    "trades": 153,
    "sum_r_net": -41.017,
    "net_inr": -40443.24
   },
   "2024-04": {
    "trades": 239,
    "sum_r_net": 84.984,
    "net_inr": 84194.16
   },
   "2024-05": {
    "trades": 232,
    "sum_r_net": 10.471,
    "net_inr": 9974.36
   },
   "2024-06": {
    "trades": 238,
    "sum_r_net": 15.551,
    "net_inr": 13206.16
   },
   "2024-07": {
    "trades": 165,
    "sum_r_net": -7.441,
    "net_inr": -6988.79
   },
   "2024-08": {
    "trades": 227,
    "sum_r_net": -36.013,
    "net_inr": -35191.41
   },
   "2024-09": {
    "trades": 183,
    "sum_r_net": -13.106,
    "net_inr": -13967.97
   },
   "2024-10": {
    "trades": 161,
    "sum_r_net": -45.095,
    "net_inr": -45282.75
   },
   "2024-11": {
    "trades": 181,
    "sum_r_net": -41.84,
    "net_inr": -40085.04
   },
   "2024-12": {
    "trades": 167,
    "sum_r_net": 21.053,
    "net_inr": 19679.16
   },
   "2025-01": {
    "trades": 179,
    "sum_r_net": -77.062,
    "net_inr": -73830.31
   },
   "2025-02": {
    "trades": 244,
    "sum_r_net": -115.396,
    "net_inr": -111760.47
   },
   "2025-03": {
    "trades": 216,
    "sum_r_net": 23.463,
    "net_inr": 23478.65
   },
   "2025-04": {
    "trades": 194,
    "sum_r_net": 33.022,
    "net_inr": 32447.86
   },
   "2025-05": {
    "trades": 192,
    "sum_r_net": 19.254,
    "net_inr": 19031.37
   },
   "2025-06": {
    "trades": 189,
    "sum_r_net": -3.852,
    "net_inr": -3999.16
   },
   "2025-07": {
    "trades": 215,
    "sum_r_net": -53.626,
    "net_inr": -52614.79
   },
   "2025-08": {
    "trades": 212,
    "sum_r_net": -49.869,
    "net_inr": -48097.78
   },
   "2025-09": {
    "trades": 199,
    "sum_r_net": 24.501,
    "net_inr": 24719.79
   },
   "2025-10": {
    "trades": 213,
    "sum_r_net": 35.243,
    "net_inr": 34461.15
   }
  }
 },
 "skipped_entries": {
  "total": 130,
  "by_reason": {
   "below 1 share by risk or capital": 130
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
  "checked": 12163,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 12163,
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
  "cuts": 735,
  "values_compared": 2328468,
  "engine_trades_compared": 124134
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
