# reclaim_ma20@1: revision_development stage

Experiment E00165, 2026-11-09. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 11997 | yes |
| average net R | > 0.0 | -0.0329 | **no** |
| profit factor (net) | >= 1.1 | 0.92 | **no** |
| no look-ahead | 0 differences on data cut at the decision | {'price scale': 85} | **no** |

```json
{
 "trades": 11997,
 "win_rate": 0.4534,
 "avg_r": 0.0446,
 "avg_r_net": -0.0329,
 "sum_r_net": -395.12,
 "profit_factor": 0.92,
 "max_drawdown_r": 595.95,
 "net_inr": -214481.91,
 "costs_inr": 798122.24,
 "avg_hold_days": 5.0,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 1157,
   "avg_r_net": 0.0851
  },
  "2021": {
   "trades": 2225,
   "avg_r_net": -0.0246
  },
  "2022": {
   "trades": 2115,
   "avg_r_net": -0.1005
  },
  "2023": {
   "trades": 2167,
   "avg_r_net": 0.0398
  },
  "2024": {
   "trades": 2303,
   "avg_r_net": -0.0366
  },
  "2025": {
   "trades": 2030,
   "avg_r_net": -0.1123
  }
 },
 "performance": {
  "trades": 11997,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.507,
  "sortino": -0.626,
  "recovery_factor": -0.663,
  "worst_trade_r": -5.0501,
  "tail_loss_5pct_r": -1.3533,
  "worst_month_r": -114.321,
  "round_trips_per_year": 2248.3,
  "turnover_inr_per_year": 107062184.0,
  "cost_to_gross_profit": 0.1669,
  "cost_to_total_gross": 1.3675,
  "exposure": 0.9995,
  "avg_open_positions": 36.967,
  "max_consecutive_losses": 46,
  "positive_months": 0.4844,
  "monthly": {
   "2020-07": {
    "trades": 177,
    "sum_r_net": -23.574,
    "net_inr": -17946.88
   },
   "2020-08": {
    "trades": 201,
    "sum_r_net": 15.173,
    "net_inr": 19855.52
   },
   "2020-09": {
    "trades": 165,
    "sum_r_net": -24.523,
    "net_inr": -21939.06
   },
   "2020-10": {
    "trades": 223,
    "sum_r_net": 6.274,
    "net_inr": 7456.96
   },
   "2020-11": {
    "trades": 196,
    "sum_r_net": 73.761,
    "net_inr": 73525.38
   },
   "2020-12": {
    "trades": 150,
    "sum_r_net": 40.816,
    "net_inr": 40570.59
   },
   "2021-01": {
    "trades": 157,
    "sum_r_net": -21.67,
    "net_inr": -18148.8
   },
   "2021-02": {
    "trades": 192,
    "sum_r_net": 36.423,
    "net_inr": 36673.06
   },
   "2021-03": {
    "trades": 185,
    "sum_r_net": -29.529,
    "net_inr": -26554.26
   },
   "2021-04": {
    "trades": 182,
    "sum_r_net": -24.158,
    "net_inr": -21406.99
   },
   "2021-05": {
    "trades": 193,
    "sum_r_net": 26.373,
    "net_inr": 28136.05
   },
   "2021-06": {
    "trades": 140,
    "sum_r_net": 9.913,
    "net_inr": 12265.7
   },
   "2021-07": {
    "trades": 212,
    "sum_r_net": 15.57,
    "net_inr": 16189.63
   },
   "2021-08": {
    "trades": 168,
    "sum_r_net": 3.451,
    "net_inr": 3342.27
   },
   "2021-09": {
    "trades": 197,
    "sum_r_net": 25.466,
    "net_inr": 26391.39
   },
   "2021-10": {
    "trades": 160,
    "sum_r_net": -21.335,
    "net_inr": -18701.45
   },
   "2021-11": {
    "trades": 210,
    "sum_r_net": -41.111,
    "net_inr": -38667.57
   },
   "2021-12": {
    "trades": 216,
    "sum_r_net": -48.77,
    "net_inr": -44484.75
   },
   "2022-01": {
    "trades": 178,
    "sum_r_net": 53.565,
    "net_inr": 53317.72
   },
   "2022-02": {
    "trades": 171,
    "sum_r_net": -96.963,
    "net_inr": -92110.88
   },
   "2022-03": {
    "trades": 226,
    "sum_r_net": 11.715,
    "net_inr": 11832.91
   },
   "2022-04": {
    "trades": 127,
    "sum_r_net": 18.78,
    "net_inr": 19309.31
   },
   "2022-05": {
    "trades": 117,
    "sum_r_net": -43.55,
    "net_inr": -40358.24
   },
   "2022-06": {
    "trades": 214,
    "sum_r_net": -74.822,
    "net_inr": -68140.13
   },
   "2022-07": {
    "trades": 220,
    "sum_r_net": 44.329,
    "net_inr": 44866.62
   },
   "2022-08": {
    "trades": 132,
    "sum_r_net": 30.471,
    "net_inr": 32598.97
   },
   "2022-09": {
    "trades": 178,
    "sum_r_net": -60.868,
    "net_inr": -53196.97
   },
   "2022-10": {
    "trades": 212,
    "sum_r_net": -11.481,
    "net_inr": -6825.87
   },
   "2022-11": {
    "trades": 158,
    "sum_r_net": -6.189,
    "net_inr": -2999.43
   },
   "2022-12": {
    "trades": 189,
    "sum_r_net": -56.287,
    "net_inr": -43402.42
   },
   "2023-01": {
    "trades": 228,
    "sum_r_net": -26.936,
    "net_inr": -29134.01
   },
   "2023-02": {
    "trades": 161,
    "sum_r_net": -38.553,
    "net_inr": -39899.08
   },
   "2023-03": {
    "trades": 191,
    "sum_r_net": -65.114,
    "net_inr": -63428.41
   },
   "2023-04": {
    "trades": 190,
    "sum_r_net": 18.378,
    "net_inr": 18114.52
   },
   "2023-05": {
    "trades": 146,
    "sum_r_net": 62.95,
    "net_inr": 54590.66
   },
   "2023-06": {
    "trades": 148,
    "sum_r_net": 41.374,
    "net_inr": 40293.82
   },
   "2023-07": {
    "trades": 186,
    "sum_r_net": 21.266,
    "net_inr": 21036.19
   },
   "2023-08": {
    "trades": 194,
    "sum_r_net": -23.293,
    "net_inr": -22904.14
   },
   "2023-09": {
    "trades": 188,
    "sum_r_net": 30.94,
    "net_inr": 31720.13
   },
   "2023-10": {
    "trades": 210,
    "sum_r_net": -54.945,
    "net_inr": -51922.73
   },
   "2023-11": {
    "trades": 217,
    "sum_r_net": 61.463,
    "net_inr": 61459.45
   },
   "2023-12": {
    "trades": 118,
    "sum_r_net": 51.987,
    "net_inr": 52728.19
   },
   "2024-01": {
    "trades": 161,
    "sum_r_net": -0.854,
    "net_inr": 2671.33
   },
   "2024-02": {
    "trades": 213,
    "sum_r_net": -2.601,
    "net_inr": 1153.95
   },
   "2024-03": {
    "trades": 154,
    "sum_r_net": -44.708,
    "net_inr": -43180.9
   },
   "2024-04": {
    "trades": 234,
    "sum_r_net": 80.948,
    "net_inr": 81924.17
   },
   "2024-05": {
    "trades": 231,
    "sum_r_net": 6.93,
    "net_inr": 8810.55
   },
   "2024-06": {
    "trades": 236,
    "sum_r_net": 15.411,
    "net_inr": 15143.35
   },
   "2024-07": {
    "trades": 164,
    "sum_r_net": -10.011,
    "net_inr": -6231.05
   },
   "2024-08": {
    "trades": 228,
    "sum_r_net": -42.308,
    "net_inr": -36971.63
   },
   "2024-09": {
    "trades": 183,
    "sum_r_net": -15.018,
    "net_inr": -12474.14
   },
   "2024-10": {
    "trades": 163,
    "sum_r_net": -49.832,
    "net_inr": -45190.45
   },
   "2024-11": {
    "trades": 183,
    "sum_r_net": -46.736,
    "net_inr": -41446.21
   },
   "2024-12": {
    "trades": 167,
    "sum_r_net": 15.557,
    "net_inr": 18833.8
   },
   "2025-01": {
    "trades": 178,
    "sum_r_net": -55.609,
    "net_inr": -49283.87
   },
   "2025-02": {
    "trades": 241,
    "sum_r_net": -114.321,
    "net_inr": -107020.33
   },
   "2025-03": {
    "trades": 216,
    "sum_r_net": 25.088,
    "net_inr": 27065.2
   },
   "2025-04": {
    "trades": 197,
    "sum_r_net": 25.683,
    "net_inr": 30235.42
   },
   "2025-05": {
    "trades": 195,
    "sum_r_net": 5.533,
    "net_inr": 14011.08
   },
   "2025-06": {
    "trades": 188,
    "sum_r_net": -9.486,
    "net_inr": -4848.2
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
 "look_ahead_audit": {
  "strategy": "reclaim_ma20@1",
  "clean": false,
  "violations_total": 85,
  "by_test": {
   "price scale": 85
  },
  "shown": [
   {
    "test": "price scale",
    "where": "DBREALTY 2023-05-29",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-07-06",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2020-11-03",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2021-10-12",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-01-27",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-08-25",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2021-07-16",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2021-08-24",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2021-09-23",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2021-10-29",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2021-12-28",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2022-05-13",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2021-11-04",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2021-11-24",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2022-02-28",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2020-08-17",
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
    "where": "GAIL 2022-10-10",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2022-11-15",
    "detail": "signal True on prices as given, False after the change"
   }
  ],
  "cuts": 775,
  "values_compared": 2558859,
  "engine_trades_compared": 121700
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
