# breakout_20d@1: revision_development stage

Experiment E00404, 2026-12-12. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 13855 | yes |
| average net R | > 0.0 | -0.057 | **no** |
| profit factor (net) | >= 1.1 | 0.871 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {'price scale': 75} | **no** |

```json
{
 "trades": 13855,
 "win_rate": 0.4403,
 "avg_r": 0.011,
 "avg_r_net": -0.057,
 "sum_r_net": -789.14,
 "profit_factor": 0.871,
 "max_drawdown_r": 972.45,
 "net_inr": -769351.79,
 "costs_inr": 913323.34,
 "avg_hold_days": 4.6,
 "data_ended": 1,
 "by_year": {
  "2020": {
   "trades": 1622,
   "avg_r_net": 0.0599
  },
  "2021": {
   "trades": 2622,
   "avg_r_net": -0.0178
  },
  "2022": {
   "trades": 2222,
   "avg_r_net": -0.0982
  },
  "2023": {
   "trades": 2973,
   "avg_r_net": -0.0004
  },
  "2024": {
   "trades": 2590,
   "avg_r_net": -0.135
  },
  "2025": {
   "trades": 1826,
   "avg_r_net": -0.1481
  }
 },
 "performance": {
  "trades": 13855,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -1.312,
  "sortino": -1.502,
  "recovery_factor": -0.811,
  "worst_trade_r": -3.7034,
  "tail_loss_5pct_r": -1.2453,
  "worst_month_r": -65.22,
  "round_trips_per_year": 2596.5,
  "turnover_inr_per_year": 123721591.0,
  "cost_to_gross_profit": 0.1633,
  "cost_to_total_gross": 6.3438,
  "exposure": 0.9969,
  "avg_open_positions": 40.134,
  "max_consecutive_losses": 79,
  "positive_months": 0.3125,
  "monthly": {
   "2020-07": {
    "trades": 248,
    "sum_r_net": 13.23,
    "net_inr": 12937.62
   },
   "2020-08": {
    "trades": 333,
    "sum_r_net": 18.328,
    "net_inr": 19327.65
   },
   "2020-09": {
    "trades": 145,
    "sum_r_net": -37.06,
    "net_inr": -36624.36
   },
   "2020-10": {
    "trades": 183,
    "sum_r_net": -15.35,
    "net_inr": -14869.17
   },
   "2020-11": {
    "trades": 292,
    "sum_r_net": 80.312,
    "net_inr": 79138.96
   },
   "2020-12": {
    "trades": 355,
    "sum_r_net": 14.368,
    "net_inr": 14256.08
   },
   "2021-01": {
    "trades": 312,
    "sum_r_net": 5.587,
    "net_inr": 4715.96
   },
   "2021-02": {
    "trades": 211,
    "sum_r_net": 40.084,
    "net_inr": 39470.46
   },
   "2021-03": {
    "trades": 172,
    "sum_r_net": -20.881,
    "net_inr": -20084.41
   },
   "2021-04": {
    "trades": 158,
    "sum_r_net": 6.584,
    "net_inr": 7073.83
   },
   "2021-05": {
    "trades": 253,
    "sum_r_net": 28.164,
    "net_inr": 27979.67
   },
   "2021-06": {
    "trades": 305,
    "sum_r_net": 15.346,
    "net_inr": 15549.53
   },
   "2021-07": {
    "trades": 271,
    "sum_r_net": -4.357,
    "net_inr": -4041.91
   },
   "2021-08": {
    "trades": 192,
    "sum_r_net": -7.503,
    "net_inr": -8422.59
   },
   "2021-09": {
    "trades": 327,
    "sum_r_net": -17.998,
    "net_inr": -16850.2
   },
   "2021-10": {
    "trades": 235,
    "sum_r_net": -30.266,
    "net_inr": -29348.37
   },
   "2021-11": {
    "trades": 115,
    "sum_r_net": -21.594,
    "net_inr": -21391.41
   },
   "2021-12": {
    "trades": 85,
    "sum_r_net": -23.25,
    "net_inr": -22704.12
   },
   "2022-01": {
    "trades": 255,
    "sum_r_net": -7.329,
    "net_inr": -6530.28
   },
   "2022-02": {
    "trades": 78,
    "sum_r_net": -37.672,
    "net_inr": -35464.99
   },
   "2022-03": {
    "trades": 154,
    "sum_r_net": -29.391,
    "net_inr": -27967.15
   },
   "2022-04": {
    "trades": 266,
    "sum_r_net": -8.96,
    "net_inr": -8694.1
   },
   "2022-05": {
    "trades": 51,
    "sum_r_net": -22.759,
    "net_inr": -21888.57
   },
   "2022-06": {
    "trades": 79,
    "sum_r_net": -32.052,
    "net_inr": -31145.42
   },
   "2022-07": {
    "trades": 290,
    "sum_r_net": 52.151,
    "net_inr": 49286.08
   },
   "2022-08": {
    "trades": 343,
    "sum_r_net": -18.994,
    "net_inr": -20088.24
   },
   "2022-09": {
    "trades": 229,
    "sum_r_net": -25.231,
    "net_inr": -24707.13
   },
   "2022-10": {
    "trades": 91,
    "sum_r_net": -13.961,
    "net_inr": -13523.95
   },
   "2022-11": {
    "trades": 227,
    "sum_r_net": -13.258,
    "net_inr": -12540.96
   },
   "2022-12": {
    "trades": 197,
    "sum_r_net": -49.9,
    "net_inr": -48833.29
   },
   "2023-01": {
    "trades": 127,
    "sum_r_net": -49.367,
    "net_inr": -48372.76
   },
   "2023-02": {
    "trades": 117,
    "sum_r_net": -30.897,
    "net_inr": -30073.37
   },
   "2023-03": {
    "trades": 105,
    "sum_r_net": -31.28,
    "net_inr": -31078.13
   },
   "2023-04": {
    "trades": 188,
    "sum_r_net": 14.29,
    "net_inr": 14456.62
   },
   "2023-05": {
    "trades": 378,
    "sum_r_net": 56.95,
    "net_inr": 55578.19
   },
   "2023-06": {
    "trades": 349,
    "sum_r_net": 32.06,
    "net_inr": 31899.42
   },
   "2023-07": {
    "trades": 304,
    "sum_r_net": 2.286,
    "net_inr": 3071.26
   },
   "2023-08": {
    "trades": 249,
    "sum_r_net": -58.752,
    "net_inr": -57373.7
   },
   "2023-09": {
    "trades": 290,
    "sum_r_net": -24.12,
    "net_inr": -23817.48
   },
   "2023-10": {
    "trades": 130,
    "sum_r_net": -52.568,
    "net_inr": -51042.96
   },
   "2023-11": {
    "trades": 257,
    "sum_r_net": 44.955,
    "net_inr": 44340.45
   },
   "2023-12": {
    "trades": 409,
    "sum_r_net": 72.765,
    "net_inr": 70590.79
   },
   "2024-01": {
    "trades": 343,
    "sum_r_net": -14.646,
    "net_inr": -14112.41
   },
   "2024-02": {
    "trades": 269,
    "sum_r_net": 0.07,
    "net_inr": -665.64
   },
   "2024-03": {
    "trades": 120,
    "sum_r_net": -46.015,
    "net_inr": -45738.22
   },
   "2024-04": {
    "trades": 239,
    "sum_r_net": 2.077,
    "net_inr": 2059.68
   },
   "2024-05": {
    "trades": 265,
    "sum_r_net": -34.972,
    "net_inr": -36945.15
   },
   "2024-06": {
    "trades": 261,
    "sum_r_net": -65.22,
    "net_inr": -64246.6
   },
   "2024-07": {
    "trades": 288,
    "sum_r_net": 7.357,
    "net_inr": 7211.19
   },
   "2024-08": {
    "trades": 173,
    "sum_r_net": -24.435,
    "net_inr": -24104.75
   },
   "2024-09": {
    "trades": 264,
    "sum_r_net": -32.147,
    "net_inr": -30638.65
   },
   "2024-10": {
    "trades": 113,
    "sum_r_net": -52.159,
    "net_inr": -49820.96
   },
   "2024-11": {
    "trades": 87,
    "sum_r_net": -47.207,
    "net_inr": -44901.19
   },
   "2024-12": {
    "trades": 233,
    "sum_r_net": -24.209,
    "net_inr": -24943.71
   },
   "2025-01": {
    "trades": 97,
    "sum_r_net": -53.147,
    "net_inr": -50347.61
   },
   "2025-02": {
    "trades": 93,
    "sum_r_net": -54.39,
    "net_inr": -53108.15
   },
   "2025-03": {
    "trades": 162,
    "sum_r_net": 18.418,
    "net_inr": 17889.41
   },
   "2025-04": {
    "trades": 242,
    "sum_r_net": -40.414,
    "net_inr": -39982.22
   },
   "2025-05": {
    "trades": 225,
    "sum_r_net": -1.944,
    "net_inr": -2976.72
   },
   "2025-06": {
    "trades": 237,
    "sum_r_net": -48.318,
    "net_inr": -46701.72
   },
   "2025-07": {
    "trades": 217,
    "sum_r_net": -55.344,
    "net_inr": -54446.47
   },
   "2025-08": {
    "trades": 112,
    "sum_r_net": -17.623,
    "net_inr": -17800.7
   },
   "2025-09": {
    "trades": 256,
    "sum_r_net": -17.496,
    "net_inr": -18488.7
   },
   "2025-10": {
    "trades": 204,
    "sum_r_net": -0.09,
    "net_inr": 1263.95
   }
  }
 },
 "skipped_entries": {
  "total": 329,
  "by_reason": {
   "below 1 share by risk or capital": 329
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
  "checked": 13855,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 13855,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "breakout_20d@1",
  "clean": false,
  "violations_total": 75,
  "by_test": {
   "price scale": 75
  },
  "shown": [
   {
    "test": "price scale",
    "where": "DBREALTY 2022-01-11",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2022-01-17",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2022-06-08",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2022-08-30",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2022-09-08",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DBREALTY 2023-03-08",
    "detail": "signal True on prices as given, False after the change"
   },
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
    "where": "DCBBANK 2021-09-06",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2021-11-18",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2022-04-18",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2020-09-17",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2020-09-25",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2020-09-29",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2020-10-19",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2020-12-14",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2021-01-04",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2022-01-18",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2020-11-25",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2022-01-19",
    "detail": "signal True on prices as given, False after the change"
   }
  ],
  "cuts": 711,
  "values_compared": 2271342,
  "engine_trades_compared": 146060
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
