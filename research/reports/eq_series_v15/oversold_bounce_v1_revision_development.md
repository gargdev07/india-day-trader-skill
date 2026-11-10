# oversold_bounce@1: revision_development stage

Experiment E00247, 2026-11-11. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 2359 | yes |
| average net R | > 0.0 | 0.04 | yes |
| profit factor (net) | >= 1.1 | 1.122 | yes |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {'price scale': 60} | **no** |

```json
{
 "trades": 2359,
 "win_rate": 0.5189,
 "avg_r": 0.101,
 "avg_r_net": 0.04,
 "sum_r_net": 94.28,
 "profit_factor": 1.122,
 "max_drawdown_r": 77.41,
 "net_inr": 97629.04,
 "costs_inr": 139560.07,
 "avg_hold_days": 5.2,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 83,
   "avg_r_net": 0.2768
  },
  "2021": {
   "trades": 286,
   "avg_r_net": 0.0016
  },
  "2022": {
   "trades": 646,
   "avg_r_net": 0.0491
  },
  "2023": {
   "trades": 377,
   "avg_r_net": 0.0741
  },
  "2024": {
   "trades": 451,
   "avg_r_net": -0.0569
  },
  "2025": {
   "trades": 516,
   "avg_r_net": 0.0714
  }
 },
 "performance": {
  "trades": 2359,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.444,
  "sortino": 0.808,
  "recovery_factor": 1.218,
  "worst_trade_r": -2.1525,
  "tail_loss_5pct_r": -1.1849,
  "worst_month_r": -24.177,
  "round_trips_per_year": 442.1,
  "turnover_inr_per_year": 17830042.0,
  "cost_to_gross_profit": 0.1518,
  "cost_to_total_gross": 0.5884,
  "exposure": 0.7789,
  "avg_open_positions": 7.542,
  "max_consecutive_losses": 27,
  "positive_months": 0.5156,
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
    "trades": 44,
    "sum_r_net": 12.524,
    "net_inr": 12270.69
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
    "trades": 24,
    "sum_r_net": -1.908,
    "net_inr": -1468.67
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
    "trades": 39,
    "sum_r_net": -18.263,
    "net_inr": -18177.53
   },
   "2021-12": {
    "trades": 85,
    "sum_r_net": 13.75,
    "net_inr": 13369.72
   },
   "2022-01": {
    "trades": 9,
    "sum_r_net": 0.164,
    "net_inr": 192.14
   },
   "2022-02": {
    "trades": 80,
    "sum_r_net": -7.807,
    "net_inr": -8093.3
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
    "trades": 137,
    "sum_r_net": -9.219,
    "net_inr": -7654.28
   },
   "2022-06": {
    "trades": 116,
    "sum_r_net": 12.313,
    "net_inr": 12265.78
   },
   "2022-07": {
    "trades": 10,
    "sum_r_net": 2.347,
    "net_inr": 2027.64
   },
   "2022-08": {
    "trades": 3,
    "sum_r_net": 1.606,
    "net_inr": 1527.65
   },
   "2022-09": {
    "trades": 8,
    "sum_r_net": -1.453,
    "net_inr": -1369.66
   },
   "2022-10": {
    "trades": 50,
    "sum_r_net": 11.899,
    "net_inr": 11976.9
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
    "trades": 79,
    "sum_r_net": -5.861,
    "net_inr": -5522.1
   },
   "2023-02": {
    "trades": 89,
    "sum_r_net": -17.469,
    "net_inr": -16543.51
   },
   "2023-03": {
    "trades": 92,
    "sum_r_net": 10.102,
    "net_inr": 10034.46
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
    "trades": 53,
    "sum_r_net": 20.352,
    "net_inr": 19790.92
   },
   "2023-12": {
    "trades": 4,
    "sum_r_net": 0.092,
    "net_inr": 102.35
   },
   "2024-01": {
    "trades": 13,
    "sum_r_net": -4.462,
    "net_inr": -4156.05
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
    "trades": 21,
    "sum_r_net": 5.343,
    "net_inr": 5351.68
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
    "trades": 21,
    "sum_r_net": -0.989,
    "net_inr": -1025.09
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
    "trades": 34,
    "sum_r_net": -8.362,
    "net_inr": -7978.22
   },
   "2025-01": {
    "trades": 148,
    "sum_r_net": -24.177,
    "net_inr": -22279.04
   },
   "2025-02": {
    "trades": 103,
    "sum_r_net": -10.894,
    "net_inr": -8987.88
   },
   "2025-03": {
    "trades": 102,
    "sum_r_net": 47.696,
    "net_inr": 46066.68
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
    "trades": 3,
    "sum_r_net": -0.349,
    "net_inr": -333.72
   },
   "2025-07": {
    "trades": 17,
    "sum_r_net": -15.585,
    "net_inr": -14733.6
   },
   "2025-08": {
    "trades": 72,
    "sum_r_net": -4.841,
    "net_inr": -4994.56
   },
   "2025-09": {
    "trades": 30,
    "sum_r_net": 12.259,
    "net_inr": 12044.46
   },
   "2025-10": {
    "trades": 30,
    "sum_r_net": 15.199,
    "net_inr": 14330.46
   }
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
  "checked": 2359,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 2359,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "oversold_bounce@1",
  "clean": false,
  "violations_total": 60,
  "by_test": {
   "price scale": 60
  },
  "shown": [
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
    "where": "DBREALTY 2023-02-09",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-02-15",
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
    "where": "DCBBANK 2021-08-24",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-03-09",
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
    "where": "GAIL 2020-09-23",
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
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-12-07",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2022-06-21",
    "detail": "signal True on prices as given, False after the change"
   }
  ],
  "cuts": 736,
  "values_compared": 2530704,
  "engine_trades_compared": 22316
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
