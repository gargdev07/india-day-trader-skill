# oversold_bounce@1: revision_development stage

Experiment E00310, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 2375 | yes |
| average net R | > 0.0 | 0.0412 | yes |
| profit factor (net) | >= 1.1 | 1.126 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {'price scale': 53} | **no** |

```json
{
 "trades": 2375,
 "win_rate": 0.5196,
 "avg_r": 0.1022,
 "avg_r_net": 0.0412,
 "sum_r_net": 97.82,
 "profit_factor": 1.126,
 "max_drawdown_r": 77.48,
 "net_inr": 100702.61,
 "costs_inr": 140458.47,
 "avg_hold_days": 5.2,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 82,
   "avg_r_net": 0.2677
  },
  "2021": {
   "trades": 289,
   "avg_r_net": 0.0043
  },
  "2022": {
   "trades": 650,
   "avg_r_net": 0.053
  },
  "2023": {
   "trades": 378,
   "avg_r_net": 0.0718
  },
  "2024": {
   "trades": 455,
   "avg_r_net": -0.0576
  },
  "2025": {
   "trades": 521,
   "avg_r_net": 0.0753
  }
 },
 "performance": {
  "trades": 2375,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.458,
  "sortino": 0.842,
  "recovery_factor": 1.262,
  "worst_trade_r": -2.1525,
  "tail_loss_5pct_r": -1.1841,
  "worst_month_r": -24.177,
  "round_trips_per_year": 445.1,
  "turnover_inr_per_year": 17939821.0,
  "cost_to_gross_profit": 0.1517,
  "cost_to_total_gross": 0.5824,
  "exposure": 0.7763,
  "avg_open_positions": 7.596,
  "max_consecutive_losses": 27,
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
    "trades": 14,
    "sum_r_net": 5.027,
    "net_inr": 4827.46
   },
   "2020-10": {
    "trades": 43,
    "sum_r_net": 11.503,
    "net_inr": 11253.33
   },
   "2020-11": {
    "trades": 15,
    "sum_r_net": 4.68,
    "net_inr": 4579.27
   },
   "2020-12": {
    "trades": 3,
    "sum_r_net": -0.558,
    "net_inr": -550.04
   },
   "2021-01": {
    "trades": 1,
    "sum_r_net": -1.042,
    "net_inr": -957.87
   },
   "2021-02": {
    "trades": 11,
    "sum_r_net": 7.222,
    "net_inr": 6907.41
   },
   "2021-03": {
    "trades": 14,
    "sum_r_net": 1.831,
    "net_inr": 1663.88
   },
   "2021-04": {
    "trades": 25,
    "sum_r_net": -2.013,
    "net_inr": -1571.5
   },
   "2021-05": {
    "trades": 7,
    "sum_r_net": 5.739,
    "net_inr": 5706.1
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
    "trades": 62,
    "sum_r_net": -5.805,
    "net_inr": -5715.92
   },
   "2021-09": {
    "trades": 19,
    "sum_r_net": 5.521,
    "net_inr": 5323.69
   },
   "2021-10": {
    "trades": 11,
    "sum_r_net": -6.683,
    "net_inr": -6565.8
   },
   "2021-11": {
    "trades": 40,
    "sum_r_net": -18.099,
    "net_inr": -18016.77
   },
   "2021-12": {
    "trades": 86,
    "sum_r_net": 14.497,
    "net_inr": 14114.31
   },
   "2022-01": {
    "trades": 9,
    "sum_r_net": 0.164,
    "net_inr": 192.14
   },
   "2022-02": {
    "trades": 81,
    "sum_r_net": -7.133,
    "net_inr": -7422.6
   },
   "2022-03": {
    "trades": 119,
    "sum_r_net": 12.963,
    "net_inr": 12406.09
   },
   "2022-04": {
    "trades": 11,
    "sum_r_net": -3.15,
    "net_inr": -2821.05
   },
   "2022-05": {
    "trades": 136,
    "sum_r_net": -9.092,
    "net_inr": -7528.98
   },
   "2022-06": {
    "trades": 117,
    "sum_r_net": 12.897,
    "net_inr": 12831.54
   },
   "2022-07": {
    "trades": 11,
    "sum_r_net": 1.28,
    "net_inr": 987.63
   },
   "2022-08": {
    "trades": 3,
    "sum_r_net": 2.161,
    "net_inr": 2119.5
   },
   "2022-09": {
    "trades": 8,
    "sum_r_net": -1.453,
    "net_inr": -1369.66
   },
   "2022-10": {
    "trades": 50,
    "sum_r_net": 12.779,
    "net_inr": 12850.17
   },
   "2022-11": {
    "trades": 32,
    "sum_r_net": -0.551,
    "net_inr": -544.14
   },
   "2022-12": {
    "trades": 27,
    "sum_r_net": 0.254,
    "net_inr": 69.58
   },
   "2023-01": {
    "trades": 81,
    "sum_r_net": -4.876,
    "net_inr": -4567.43
   },
   "2023-02": {
    "trades": 89,
    "sum_r_net": -17.469,
    "net_inr": -16543.51
   },
   "2023-03": {
    "trades": 92,
    "sum_r_net": 9.965,
    "net_inr": 9899.51
   },
   "2023-04": {
    "trades": 43,
    "sum_r_net": 37.153,
    "net_inr": 36518.21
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
    "trades": 54,
    "sum_r_net": 19.684,
    "net_inr": 19127.76
   },
   "2023-12": {
    "trades": 4,
    "sum_r_net": 0.092,
    "net_inr": 102.35
   },
   "2024-01": {
    "trades": 14,
    "sum_r_net": -4.713,
    "net_inr": -4399.48
   },
   "2024-02": {
    "trades": 33,
    "sum_r_net": -1.12,
    "net_inr": -604.46
   },
   "2024-03": {
    "trades": 35,
    "sum_r_net": 2.13,
    "net_inr": 1978.31
   },
   "2024-04": {
    "trades": 22,
    "sum_r_net": 5.25,
    "net_inr": 5261.3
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
    "trades": 22,
    "sum_r_net": -1.594,
    "net_inr": -1628.75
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
    "trades": 139,
    "sum_r_net": 1.66,
    "net_inr": 2271.55
   },
   "2024-12": {
    "trades": 35,
    "sum_r_net": -7.959,
    "net_inr": -7587.98
   },
   "2025-01": {
    "trades": 148,
    "sum_r_net": -24.177,
    "net_inr": -22279.04
   },
   "2025-02": {
    "trades": 104,
    "sum_r_net": -10.762,
    "net_inr": -8856.49
   },
   "2025-03": {
    "trades": 103,
    "sum_r_net": 49.079,
    "net_inr": 47396.88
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
    "trades": 4,
    "sum_r_net": 1.499,
    "net_inr": 1096.6
   },
   "2025-07": {
    "trades": 17,
    "sum_r_net": -15.585,
    "net_inr": -14733.6
   },
   "2025-08": {
    "trades": 73,
    "sum_r_net": -5.915,
    "net_inr": -6067.79
   },
   "2025-09": {
    "trades": 30,
    "sum_r_net": 12.259,
    "net_inr": 12044.46
   },
   "2025-10": {
    "trades": 31,
    "sum_r_net": 15.277,
    "net_inr": 14403.99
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
  "clean": true,
  "checked": 2375,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 2375,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "oversold_bounce@1",
  "clean": false,
  "violations_total": 53,
  "by_test": {
   "price scale": 53
  },
  "shown": [
   {
    "test": "price scale",
    "where": "DBREALTY 2022-05-17",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2022-07-05",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2022-12-26",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-02-07",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-02-15",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-02-16",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-02-28",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-04-20",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-08-06",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-08-12",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-08-25",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-08-27",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-12-21",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-06-20",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2021-10-26",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2022-02-15",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2022-02-23",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2020-09-25",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-07-30",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-11-23",
    "detail": "signal True on prices as given, False after the change"
   }
  ],
  "cuts": 747,
  "values_compared": 2539746,
  "engine_trades_compared": 22442
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
