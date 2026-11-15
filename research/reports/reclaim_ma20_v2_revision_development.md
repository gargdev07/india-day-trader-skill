# reclaim_ma20@2: revision_development stage

Experiment E00314, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 12160 | yes |
| average net R | > 0.0 | -0.0166 | **no** |
| profit factor (net) | >= 1.1 | 0.958 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 12160,
 "win_rate": 0.4581,
 "avg_r": 0.0498,
 "avg_r_net": -0.0166,
 "sum_r_net": -201.63,
 "profit_factor": 0.958,
 "max_drawdown_r": 472.23,
 "net_inr": -190775.0,
 "costs_inr": 785721.06,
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
   "trades": 2309,
   "avg_r_net": -0.0274
  },
  "2025": {
   "trades": 2022,
   "avg_r_net": -0.0788
  }
 },
 "performance": {
  "trades": 12160,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.256,
  "sortino": -0.333,
  "recovery_factor": -0.427,
  "worst_trade_r": -4.0893,
  "tail_loss_5pct_r": -1.2096,
  "worst_month_r": -114.109,
  "round_trips_per_year": 2278.8,
  "turnover_inr_per_year": 104118143.0,
  "cost_to_gross_profit": 0.1608,
  "cost_to_total_gross": 1.3207,
  "exposure": 0.9995,
  "avg_open_positions": 37.296,
  "max_consecutive_losses": 46,
  "positive_months": 0.5156,
  "monthly": {
   "2020-07": {
    "trades": 181,
    "sum_r_net": -20.176,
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
    "sum_r_net": 11.885,
    "net_inr": 11770.49
   },
   "2020-11": {
    "trades": 203,
    "sum_r_net": 80.376,
    "net_inr": 78510.32
   },
   "2020-12": {
    "trades": 158,
    "sum_r_net": 41.722,
    "net_inr": 41042.69
   },
   "2021-01": {
    "trades": 161,
    "sum_r_net": -19.358,
    "net_inr": -18517.99
   },
   "2021-02": {
    "trades": 200,
    "sum_r_net": 42.442,
    "net_inr": 41807.52
   },
   "2021-03": {
    "trades": 192,
    "sum_r_net": -28.357,
    "net_inr": -27183.24
   },
   "2021-04": {
    "trades": 192,
    "sum_r_net": -23.267,
    "net_inr": -22486.34
   },
   "2021-05": {
    "trades": 197,
    "sum_r_net": 26.239,
    "net_inr": 26138.49
   },
   "2021-06": {
    "trades": 140,
    "sum_r_net": 15.677,
    "net_inr": 14535.51
   },
   "2021-07": {
    "trades": 213,
    "sum_r_net": 16.581,
    "net_inr": 15160.42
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
    "sum_r_net": -20.49,
    "net_inr": -19980.19
   },
   "2021-11": {
    "trades": 216,
    "sum_r_net": -42.303,
    "net_inr": -41846.02
   },
   "2021-12": {
    "trades": 220,
    "sum_r_net": -48.553,
    "net_inr": -45859.96
   },
   "2022-01": {
    "trades": 182,
    "sum_r_net": 59.799,
    "net_inr": 58350.46
   },
   "2022-02": {
    "trades": 178,
    "sum_r_net": -95.109,
    "net_inr": -91504.21
   },
   "2022-03": {
    "trades": 241,
    "sum_r_net": 8.948,
    "net_inr": 8341.76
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
    "net_inr": -65397.84
   },
   "2022-07": {
    "trades": 226,
    "sum_r_net": 50.206,
    "net_inr": 49027.98
   },
   "2022-08": {
    "trades": 136,
    "sum_r_net": 36.804,
    "net_inr": 36117.78
   },
   "2022-09": {
    "trades": 176,
    "sum_r_net": -51.755,
    "net_inr": -50281.89
   },
   "2022-10": {
    "trades": 218,
    "sum_r_net": -0.857,
    "net_inr": -433.89
   },
   "2022-11": {
    "trades": 164,
    "sum_r_net": -4.093,
    "net_inr": -3962.55
   },
   "2022-12": {
    "trades": 191,
    "sum_r_net": -46.988,
    "net_inr": -45059.9
   },
   "2023-01": {
    "trades": 235,
    "sum_r_net": -32.952,
    "net_inr": -32440.62
   },
   "2023-02": {
    "trades": 165,
    "sum_r_net": -43.937,
    "net_inr": -43626.32
   },
   "2023-03": {
    "trades": 191,
    "sum_r_net": -59.789,
    "net_inr": -58718.7
   },
   "2023-04": {
    "trades": 192,
    "sum_r_net": 22.641,
    "net_inr": 22514.26
   },
   "2023-05": {
    "trades": 146,
    "sum_r_net": 48.213,
    "net_inr": 47330.32
   },
   "2023-06": {
    "trades": 149,
    "sum_r_net": 36.791,
    "net_inr": 36071.91
   },
   "2023-07": {
    "trades": 189,
    "sum_r_net": 15.917,
    "net_inr": 15743.62
   },
   "2023-08": {
    "trades": 192,
    "sum_r_net": -23.65,
    "net_inr": -23273.74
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
    "net_inr": 66127.09
   },
   "2023-12": {
    "trades": 118,
    "sum_r_net": 53.956,
    "net_inr": 53421.84
   },
   "2024-01": {
    "trades": 162,
    "sum_r_net": 1.235,
    "net_inr": 1924.79
   },
   "2024-02": {
    "trades": 214,
    "sum_r_net": 3.404,
    "net_inr": 3158.51
   },
   "2024-03": {
    "trades": 153,
    "sum_r_net": -41.017,
    "net_inr": -40443.5
   },
   "2024-04": {
    "trades": 239,
    "sum_r_net": 84.984,
    "net_inr": 84194.41
   },
   "2024-05": {
    "trades": 232,
    "sum_r_net": 10.47,
    "net_inr": 9974.0
   },
   "2024-06": {
    "trades": 238,
    "sum_r_net": 15.55,
    "net_inr": 13178.41
   },
   "2024-07": {
    "trades": 165,
    "sum_r_net": -7.441,
    "net_inr": -6988.79
   },
   "2024-08": {
    "trades": 227,
    "sum_r_net": -36.013,
    "net_inr": -35249.35
   },
   "2024-09": {
    "trades": 183,
    "sum_r_net": -13.106,
    "net_inr": -13935.94
   },
   "2024-10": {
    "trades": 161,
    "sum_r_net": -45.095,
    "net_inr": -45300.34
   },
   "2024-11": {
    "trades": 181,
    "sum_r_net": -41.841,
    "net_inr": -40094.61
   },
   "2024-12": {
    "trades": 167,
    "sum_r_net": 20.988,
    "net_inr": 19614.91
   },
   "2025-01": {
    "trades": 180,
    "sum_r_net": -77.759,
    "net_inr": -74502.76
   },
   "2025-02": {
    "trades": 242,
    "sum_r_net": -114.109,
    "net_inr": -110493.6
   },
   "2025-03": {
    "trades": 214,
    "sum_r_net": 24.94,
    "net_inr": 24952.14
   },
   "2025-04": {
    "trades": 194,
    "sum_r_net": 33.023,
    "net_inr": 32448.0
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
    "net_inr": -48100.0
   },
   "2025-09": {
    "trades": 199,
    "sum_r_net": 24.501,
    "net_inr": 24734.3
   },
   "2025-10": {
    "trades": 213,
    "sum_r_net": 33.945,
    "net_inr": 33194.11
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
  "checked": 12160,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 12160,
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
  "cuts": 785,
  "values_compared": 2546966,
  "engine_trades_compared": 124128
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Data revision: the same rules on corrected data. Its status does not change.
