# breakout_20d@1: revision_development stage

Experiment E00237, 2026-11-11. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 13821 | yes |
| average net R | > 0.0 | -0.0577 | **no** |
| profit factor (net) | >= 1.1 | 0.869 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {'price scale': 85} | **no** |

```json
{
 "trades": 13821,
 "win_rate": 0.44,
 "avg_r": 0.0109,
 "avg_r_net": -0.0577,
 "sum_r_net": -797.88,
 "profit_factor": 0.869,
 "max_drawdown_r": 971.92,
 "net_inr": -766259.67,
 "costs_inr": 915042.52,
 "avg_hold_days": 4.6,
 "data_ended": 1,
 "by_year": {
  "2020": {
   "trades": 1607,
   "avg_r_net": 0.0601
  },
  "2021": {
   "trades": 2608,
   "avg_r_net": -0.0211
  },
  "2022": {
   "trades": 2222,
   "avg_r_net": -0.0988
  },
  "2023": {
   "trades": 2969,
   "avg_r_net": -0.0036
  },
  "2024": {
   "trades": 2580,
   "avg_r_net": -0.1328
  },
  "2025": {
   "trades": 1835,
   "avg_r_net": -0.1453
  }
 },
 "performance": {
  "trades": 13821,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -1.322,
  "sortino": -1.513,
  "recovery_factor": -0.821,
  "worst_trade_r": -4.4258,
  "tail_loss_5pct_r": -1.2549,
  "worst_month_r": -64.066,
  "round_trips_per_year": 2590.1,
  "turnover_inr_per_year": 124207826.0,
  "cost_to_gross_profit": 0.1638,
  "cost_to_total_gross": 6.1502,
  "exposure": 0.9969,
  "avg_open_positions": 40.006,
  "max_consecutive_losses": 78,
  "positive_months": 0.2969,
  "monthly": {
   "2020-07": {
    "trades": 246,
    "sum_r_net": 5.89,
    "net_inr": 5610.59
   },
   "2020-08": {
    "trades": 329,
    "sum_r_net": 22.451,
    "net_inr": 22823.45
   },
   "2020-09": {
    "trades": 142,
    "sum_r_net": -36.651,
    "net_inr": -36228.22
   },
   "2020-10": {
    "trades": 181,
    "sum_r_net": -14.025,
    "net_inr": -13551.25
   },
   "2020-11": {
    "trades": 290,
    "sum_r_net": 80.335,
    "net_inr": 79155.64
   },
   "2020-12": {
    "trades": 353,
    "sum_r_net": 14.936,
    "net_inr": 14822.82
   },
   "2021-01": {
    "trades": 312,
    "sum_r_net": 3.64,
    "net_inr": 2918.66
   },
   "2021-02": {
    "trades": 210,
    "sum_r_net": 40.938,
    "net_inr": 40324.33
   },
   "2021-03": {
    "trades": 169,
    "sum_r_net": -23.2,
    "net_inr": -22346.07
   },
   "2021-04": {
    "trades": 158,
    "sum_r_net": 6.584,
    "net_inr": 7074.04
   },
   "2021-05": {
    "trades": 252,
    "sum_r_net": 28.285,
    "net_inr": 28100.47
   },
   "2021-06": {
    "trades": 304,
    "sum_r_net": 13.382,
    "net_inr": 14965.33
   },
   "2021-07": {
    "trades": 269,
    "sum_r_net": -4.039,
    "net_inr": -3788.31
   },
   "2021-08": {
    "trades": 189,
    "sum_r_net": -8.695,
    "net_inr": -9540.27
   },
   "2021-09": {
    "trades": 325,
    "sum_r_net": -18.941,
    "net_inr": -16951.19
   },
   "2021-10": {
    "trades": 235,
    "sum_r_net": -30.267,
    "net_inr": -29308.15
   },
   "2021-11": {
    "trades": 115,
    "sum_r_net": -22.241,
    "net_inr": -21326.47
   },
   "2021-12": {
    "trades": 84,
    "sum_r_net": -23.407,
    "net_inr": -22913.31
   },
   "2022-01": {
    "trades": 254,
    "sum_r_net": -7.392,
    "net_inr": -6592.95
   },
   "2022-02": {
    "trades": 77,
    "sum_r_net": -36.618,
    "net_inr": -34547.47
   },
   "2022-03": {
    "trades": 153,
    "sum_r_net": -29.722,
    "net_inr": -28267.31
   },
   "2022-04": {
    "trades": 265,
    "sum_r_net": -9.903,
    "net_inr": -9614.22
   },
   "2022-05": {
    "trades": 51,
    "sum_r_net": -22.759,
    "net_inr": -21888.57
   },
   "2022-06": {
    "trades": 78,
    "sum_r_net": -31.005,
    "net_inr": -30133.32
   },
   "2022-07": {
    "trades": 291,
    "sum_r_net": 52.935,
    "net_inr": 50079.62
   },
   "2022-08": {
    "trades": 346,
    "sum_r_net": -20.098,
    "net_inr": -20367.25
   },
   "2022-09": {
    "trades": 227,
    "sum_r_net": -23.438,
    "net_inr": -22915.56
   },
   "2022-10": {
    "trades": 91,
    "sum_r_net": -18.211,
    "net_inr": -13610.61
   },
   "2022-11": {
    "trades": 229,
    "sum_r_net": -13.34,
    "net_inr": -12626.44
   },
   "2022-12": {
    "trades": 198,
    "sum_r_net": -49.166,
    "net_inr": -48084.3
   },
   "2023-01": {
    "trades": 126,
    "sum_r_net": -48.301,
    "net_inr": -47309.73
   },
   "2023-02": {
    "trades": 116,
    "sum_r_net": -31.81,
    "net_inr": -30977.29
   },
   "2023-03": {
    "trades": 105,
    "sum_r_net": -31.28,
    "net_inr": -31078.13
   },
   "2023-04": {
    "trades": 187,
    "sum_r_net": 10.457,
    "net_inr": 11172.56
   },
   "2023-05": {
    "trades": 376,
    "sum_r_net": 56.983,
    "net_inr": 55530.07
   },
   "2023-06": {
    "trades": 352,
    "sum_r_net": 33.385,
    "net_inr": 33239.9
   },
   "2023-07": {
    "trades": 304,
    "sum_r_net": -0.377,
    "net_inr": 524.99
   },
   "2023-08": {
    "trades": 247,
    "sum_r_net": -62.583,
    "net_inr": -61166.65
   },
   "2023-09": {
    "trades": 290,
    "sum_r_net": -24.121,
    "net_inr": -23832.49
   },
   "2023-10": {
    "trades": 131,
    "sum_r_net": -53.777,
    "net_inr": -51597.8
   },
   "2023-11": {
    "trades": 257,
    "sum_r_net": 44.955,
    "net_inr": 44342.81
   },
   "2023-12": {
    "trades": 408,
    "sum_r_net": 73.387,
    "net_inr": 71209.04
   },
   "2024-01": {
    "trades": 343,
    "sum_r_net": -14.646,
    "net_inr": -14137.93
   },
   "2024-02": {
    "trades": 269,
    "sum_r_net": 0.071,
    "net_inr": -665.48
   },
   "2024-03": {
    "trades": 119,
    "sum_r_net": -46.295,
    "net_inr": -46004.66
   },
   "2024-04": {
    "trades": 239,
    "sum_r_net": 2.077,
    "net_inr": 2059.68
   },
   "2024-05": {
    "trades": 263,
    "sum_r_net": -32.896,
    "net_inr": -34886.57
   },
   "2024-06": {
    "trades": 259,
    "sum_r_net": -64.066,
    "net_inr": -63116.94
   },
   "2024-07": {
    "trades": 286,
    "sum_r_net": 9.51,
    "net_inr": 9344.63
   },
   "2024-08": {
    "trades": 172,
    "sum_r_net": -23.374,
    "net_inr": -23040.89
   },
   "2024-09": {
    "trades": 264,
    "sum_r_net": -32.147,
    "net_inr": -30610.07
   },
   "2024-10": {
    "trades": 113,
    "sum_r_net": -52.16,
    "net_inr": -49756.04
   },
   "2024-11": {
    "trades": 87,
    "sum_r_net": -47.207,
    "net_inr": -44874.88
   },
   "2024-12": {
    "trades": 232,
    "sum_r_net": -24.148,
    "net_inr": -24891.53
   },
   "2025-01": {
    "trades": 95,
    "sum_r_net": -52.111,
    "net_inr": -49323.46
   },
   "2025-02": {
    "trades": 91,
    "sum_r_net": -52.416,
    "net_inr": -51252.86
   },
   "2025-03": {
    "trades": 163,
    "sum_r_net": 18.958,
    "net_inr": 18426.79
   },
   "2025-04": {
    "trades": 240,
    "sum_r_net": -40.715,
    "net_inr": -40215.1
   },
   "2025-05": {
    "trades": 225,
    "sum_r_net": -0.158,
    "net_inr": -1223.82
   },
   "2025-06": {
    "trades": 242,
    "sum_r_net": -51.899,
    "net_inr": -49931.11
   },
   "2025-07": {
    "trades": 217,
    "sum_r_net": -57.62,
    "net_inr": -56434.73
   },
   "2025-08": {
    "trades": 111,
    "sum_r_net": -18.519,
    "net_inr": -18695.48
   },
   "2025-09": {
    "trades": 258,
    "sum_r_net": -7.789,
    "net_inr": -8617.9
   },
   "2025-10": {
    "trades": 211,
    "sum_r_net": -3.501,
    "net_inr": 257.69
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
  "checked": 13821,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 13821,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "breakout_20d@1",
  "clean": false,
  "violations_total": 85,
  "by_test": {
   "price scale": 85
  },
  "shown": [
   {
    "test": "price scale",
    "where": "DBREALTY 2022-09-13",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-07-10",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-08-09",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-11-03",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-02-02",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-04-04",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-05-20",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-05-24",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-07-11",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2021-06-04",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2022-04-04",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2022-04-12",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2021-01-14",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2021-04-28",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2021-05-19",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2020-11-12",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-01-11",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2022-07-15",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2022-08-01",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GOLDBETA 2023-05-03",
    "detail": "signal True on prices as given, False after the change"
   }
  ],
  "cuts": 775,
  "values_compared": 2555920,
  "engine_trades_compared": 145438
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
