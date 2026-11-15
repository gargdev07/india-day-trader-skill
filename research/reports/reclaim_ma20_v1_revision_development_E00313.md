# reclaim_ma20@1: revision_development stage

Experiment E00313, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 11900 | yes |
| average net R | > 0.0 | -0.0182 | **no** |
| profit factor (net) | >= 1.1 | 0.954 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {'price scale': 57} | **no** |

```json
{
 "trades": 11900,
 "win_rate": 0.4589,
 "avg_r": 0.0485,
 "avg_r_net": -0.0182,
 "sum_r_net": -217.08,
 "profit_factor": 0.954,
 "max_drawdown_r": 480.89,
 "net_inr": -206197.71,
 "costs_inr": 772538.02,
 "avg_hold_days": 5.0,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 1156,
   "avg_r_net": 0.1043
  },
  "2021": {
   "trades": 2206,
   "avg_r_net": -0.011
  },
  "2022": {
   "trades": 2095,
   "avg_r_net": -0.0795
  },
  "2023": {
   "trades": 2140,
   "avg_r_net": 0.0342
  },
  "2024": {
   "trades": 2283,
   "avg_r_net": -0.0265
  },
  "2025": {
   "trades": 2020,
   "avg_r_net": -0.079
  }
 },
 "performance": {
  "trades": 11900,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.28,
  "sortino": -0.36,
  "recovery_factor": -0.451,
  "worst_trade_r": -4.0893,
  "tail_loss_5pct_r": -1.2098,
  "worst_month_r": -113.864,
  "round_trips_per_year": 2230.1,
  "turnover_inr_per_year": 102497110.0,
  "cost_to_gross_profit": 0.1622,
  "cost_to_total_gross": 1.3641,
  "exposure": 0.9995,
  "avg_open_positions": 36.502,
  "max_consecutive_losses": 46,
  "positive_months": 0.5156,
  "monthly": {
   "2020-07": {
    "trades": 176,
    "sum_r_net": -17.78,
    "net_inr": -17375.29
   },
   "2020-08": {
    "trades": 198,
    "sum_r_net": 22.566,
    "net_inr": 22224.63
   },
   "2020-09": {
    "trades": 167,
    "sum_r_net": -20.524,
    "net_inr": -20014.11
   },
   "2020-10": {
    "trades": 223,
    "sum_r_net": 8.484,
    "net_inr": 8371.51
   },
   "2020-11": {
    "trades": 195,
    "sum_r_net": 76.401,
    "net_inr": 74539.98
   },
   "2020-12": {
    "trades": 153,
    "sum_r_net": 39.622,
    "net_inr": 38945.24
   },
   "2021-01": {
    "trades": 157,
    "sum_r_net": -16.96,
    "net_inr": -16123.15
   },
   "2021-02": {
    "trades": 192,
    "sum_r_net": 37.156,
    "net_inr": 36531.0
   },
   "2021-03": {
    "trades": 185,
    "sum_r_net": -28.668,
    "net_inr": -27494.68
   },
   "2021-04": {
    "trades": 181,
    "sum_r_net": -22.967,
    "net_inr": -22187.69
   },
   "2021-05": {
    "trades": 191,
    "sum_r_net": 28.818,
    "net_inr": 28716.89
   },
   "2021-06": {
    "trades": 138,
    "sum_r_net": 14.792,
    "net_inr": 13651.31
   },
   "2021-07": {
    "trades": 209,
    "sum_r_net": 18.473,
    "net_inr": 17051.34
   },
   "2021-08": {
    "trades": 166,
    "sum_r_net": 4.903,
    "net_inr": 3996.06
   },
   "2021-09": {
    "trades": 193,
    "sum_r_net": 29.214,
    "net_inr": 27896.66
   },
   "2021-10": {
    "trades": 158,
    "sum_r_net": -19.751,
    "net_inr": -19239.75
   },
   "2021-11": {
    "trades": 210,
    "sum_r_net": -37.047,
    "net_inr": -36593.4
   },
   "2021-12": {
    "trades": 213,
    "sum_r_net": -46.652,
    "net_inr": -43959.14
   },
   "2022-01": {
    "trades": 174,
    "sum_r_net": 55.826,
    "net_inr": 54381.2
   },
   "2022-02": {
    "trades": 170,
    "sum_r_net": -95.767,
    "net_inr": -92163.82
   },
   "2022-03": {
    "trades": 226,
    "sum_r_net": 14.374,
    "net_inr": 13765.98
   },
   "2022-04": {
    "trades": 125,
    "sum_r_net": 20.449,
    "net_inr": 19994.25
   },
   "2022-05": {
    "trades": 114,
    "sum_r_net": -40.252,
    "net_inr": -39388.36
   },
   "2022-06": {
    "trades": 210,
    "sum_r_net": -68.586,
    "net_inr": -66072.09
   },
   "2022-07": {
    "trades": 220,
    "sum_r_net": 46.522,
    "net_inr": 45347.69
   },
   "2022-08": {
    "trades": 130,
    "sum_r_net": 33.511,
    "net_inr": 32827.05
   },
   "2022-09": {
    "trades": 173,
    "sum_r_net": -51.697,
    "net_inr": -50225.42
   },
   "2022-10": {
    "trades": 211,
    "sum_r_net": -6.899,
    "net_inr": -6469.53
   },
   "2022-11": {
    "trades": 160,
    "sum_r_net": -5.557,
    "net_inr": -5428.13
   },
   "2022-12": {
    "trades": 187,
    "sum_r_net": -45.838,
    "net_inr": -43910.64
   },
   "2023-01": {
    "trades": 229,
    "sum_r_net": -32.645,
    "net_inr": -32134.55
   },
   "2023-02": {
    "trades": 160,
    "sum_r_net": -43.197,
    "net_inr": -42889.54
   },
   "2023-03": {
    "trades": 188,
    "sum_r_net": -60.59,
    "net_inr": -59515.55
   },
   "2023-04": {
    "trades": 187,
    "sum_r_net": 19.591,
    "net_inr": 19468.11
   },
   "2023-05": {
    "trades": 142,
    "sum_r_net": 50.173,
    "net_inr": 49288.54
   },
   "2023-06": {
    "trades": 145,
    "sum_r_net": 37.741,
    "net_inr": 37022.1
   },
   "2023-07": {
    "trades": 186,
    "sum_r_net": 16.701,
    "net_inr": 16526.26
   },
   "2023-08": {
    "trades": 191,
    "sum_r_net": -23.852,
    "net_inr": -23475.19
   },
   "2023-09": {
    "trades": 187,
    "sum_r_net": 35.617,
    "net_inr": 35394.93
   },
   "2023-10": {
    "trades": 207,
    "sum_r_net": -51.55,
    "net_inr": -50494.93
   },
   "2023-11": {
    "trades": 213,
    "sum_r_net": 63.327,
    "net_inr": 61993.53
   },
   "2023-12": {
    "trades": 116,
    "sum_r_net": 54.263,
    "net_inr": 53726.96
   },
   "2024-01": {
    "trades": 162,
    "sum_r_net": 1.235,
    "net_inr": 1924.79
   },
   "2024-02": {
    "trades": 212,
    "sum_r_net": 2.272,
    "net_inr": 2029.1
   },
   "2024-03": {
    "trades": 152,
    "sum_r_net": -43.458,
    "net_inr": -42878.93
   },
   "2024-04": {
    "trades": 234,
    "sum_r_net": 84.576,
    "net_inr": 83789.71
   },
   "2024-05": {
    "trades": 230,
    "sum_r_net": 9.215,
    "net_inr": 8719.64
   },
   "2024-06": {
    "trades": 234,
    "sum_r_net": 18.39,
    "net_inr": 16014.43
   },
   "2024-07": {
    "trades": 162,
    "sum_r_net": -5.178,
    "net_inr": -4728.15
   },
   "2024-08": {
    "trades": 226,
    "sum_r_net": -36.291,
    "net_inr": -35526.46
   },
   "2024-09": {
    "trades": 180,
    "sum_r_net": -10.202,
    "net_inr": -11035.16
   },
   "2024-10": {
    "trades": 160,
    "sum_r_net": -44.036,
    "net_inr": -44241.58
   },
   "2024-11": {
    "trades": 181,
    "sum_r_net": -41.841,
    "net_inr": -40094.61
   },
   "2024-12": {
    "trades": 165,
    "sum_r_net": 20.878,
    "net_inr": 19505.07
   },
   "2025-01": {
    "trades": 178,
    "sum_r_net": -78.406,
    "net_inr": -75148.04
   },
   "2025-02": {
    "trades": 241,
    "sum_r_net": -113.864,
    "net_inr": -110248.39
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
    "trades": 188,
    "sum_r_net": -4.285,
    "net_inr": -4430.52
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
  "checked": 11900,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 11900,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "reclaim_ma20@1",
  "clean": false,
  "violations_total": 57,
  "by_test": {
   "price scale": 57
  },
  "shown": [
   {
    "test": "price scale",
    "where": "DBREALTY 2022-05-31",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2022-08-12",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-03-14",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-10-12",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-11-01",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-04-01",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2021-12-30",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2022-04-01",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2021-04-08",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2021-11-10",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2022-02-28",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-04-30",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-12-23",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2022-01-03",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2022-10-20",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2022-12-12",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2023-02-23",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GPPL 2020-09-25",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GPPL 2022-04-04",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GPPL 2022-06-30",
    "detail": "signal True on prices as given, False after the change"
   }
  ],
  "cuts": 771,
  "values_compared": 2518252,
  "engine_trades_compared": 120728
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
