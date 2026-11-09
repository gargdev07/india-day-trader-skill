# breakout_20d@1: revision_development stage

Experiment E00138, 2026-11-06. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 13813 | yes |
| average net R | > 0.0 | -0.0577 | **no** |
| profit factor (net) | >= 1.1 | 0.869 | **no** |
| no look-ahead | 0 differences on data cut at the decision | {'price scale': 90} | **no** |

```json
{
 "trades": 13813,
 "win_rate": 0.4399,
 "avg_r": 0.0109,
 "avg_r_net": -0.0577,
 "sum_r_net": -797.67,
 "profit_factor": 0.869,
 "max_drawdown_r": 973.08,
 "net_inr": -765875.9,
 "costs_inr": 914599.42,
 "avg_hold_days": 4.7,
 "data_ended": 1,
 "by_year": {
  "2020": {
   "trades": 1607,
   "avg_r_net": 0.0601
  },
  "2021": {
   "trades": 2606,
   "avg_r_net": -0.0194
  },
  "2022": {
   "trades": 2219,
   "avg_r_net": -0.0991
  },
  "2023": {
   "trades": 2969,
   "avg_r_net": -0.0043
  },
  "2024": {
   "trades": 2580,
   "avg_r_net": -0.1331
  },
  "2025": {
   "trades": 1832,
   "avg_r_net": -0.1461
  }
 },
 "performance": {
  "trades": 13813,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -1.322,
  "sortino": -1.509,
  "recovery_factor": -0.82,
  "worst_trade_r": -4.4258,
  "tail_loss_5pct_r": -1.2585,
  "worst_month_r": -65.117,
  "round_trips_per_year": 2588.6,
  "turnover_inr_per_year": 124148536.0,
  "cost_to_gross_profit": 0.1637,
  "cost_to_total_gross": 6.1497,
  "exposure": 0.9995,
  "avg_open_positions": 40.445,
  "max_consecutive_losses": 79,
  "positive_months": 0.2812,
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
    "trades": 301,
    "sum_r_net": 14.747,
    "net_inr": 16298.46
   },
   "2021-07": {
    "trades": 267,
    "sum_r_net": -3.116,
    "net_inr": -2887.93
   },
   "2021-08": {
    "trades": 189,
    "sum_r_net": -8.695,
    "net_inr": -9540.27
   },
   "2021-09": {
    "trades": 328,
    "sum_r_net": -20.544,
    "net_inr": -18669.94
   },
   "2021-10": {
    "trades": 234,
    "sum_r_net": -31.886,
    "net_inr": -30953.61
   },
   "2021-11": {
    "trades": 114,
    "sum_r_net": -22.343,
    "net_inr": -21424.75
   },
   "2021-12": {
    "trades": 84,
    "sum_r_net": -23.407,
    "net_inr": -22913.31
   },
   "2022-01": {
    "trades": 252,
    "sum_r_net": -6.355,
    "net_inr": -5575.48
   },
   "2022-02": {
    "trades": 76,
    "sum_r_net": -37.642,
    "net_inr": -35569.6
   },
   "2022-03": {
    "trades": 154,
    "sum_r_net": -30.48,
    "net_inr": -28736.9
   },
   "2022-04": {
    "trades": 266,
    "sum_r_net": -4.107,
    "net_inr": -3858.12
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
    "trades": 289,
    "sum_r_net": -23.493,
    "net_inr": -23235.59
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
    "trades": 409,
    "sum_r_net": 70.822,
    "net_inr": 68769.21
   },
   "2024-01": {
    "trades": 343,
    "sum_r_net": -14.646,
    "net_inr": -14137.93
   },
   "2024-02": {
    "trades": 268,
    "sum_r_net": -0.425,
    "net_inr": -1155.53
   },
   "2024-03": {
    "trades": 119,
    "sum_r_net": -46.295,
    "net_inr": -46004.66
   },
   "2024-04": {
    "trades": 239,
    "sum_r_net": 2.075,
    "net_inr": 2054.76
   },
   "2024-05": {
    "trades": 263,
    "sum_r_net": -32.896,
    "net_inr": -34886.57
   },
   "2024-06": {
    "trades": 260,
    "sum_r_net": -65.117,
    "net_inr": -64157.66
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
    "sum_r_net": -45.381,
    "net_inr": -43126.61
   },
   "2024-12": {
    "trades": 232,
    "sum_r_net": -25.196,
    "net_inr": -25879.97
   },
   "2025-01": {
    "trades": 95,
    "sum_r_net": -52.349,
    "net_inr": -49544.51
   },
   "2025-02": {
    "trades": 90,
    "sum_r_net": -51.372,
    "net_inr": -50210.8
   },
   "2025-03": {
    "trades": 163,
    "sum_r_net": 18.958,
    "net_inr": 18426.79
   },
   "2025-04": {
    "trades": 238,
    "sum_r_net": -42.625,
    "net_inr": -42086.42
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
 "look_ahead_audit": {
  "strategy": "breakout_20d@1",
  "clean": false,
  "violations_total": 90,
  "by_test": {
   "price scale": 90
  },
  "shown": [
   {
    "test": "price scale",
    "where": "DBREALTY 2023-07-10",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-07-31",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-11-03",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-01-14",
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
    "where": "ELECON 2021-06-16",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2021-08-03",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2021-11-22",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2022-04-04",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2021-03-04",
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
    "where": "GAEL 2021-07-01",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2021-07-08",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2020-11-14",
    "detail": "signal True on prices as given, False after the change"
   }
  ],
  "cuts": 776,
  "values_compared": 2528819,
  "engine_trades_compared": 145346
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
