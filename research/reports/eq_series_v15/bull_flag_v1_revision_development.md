# bull_flag@1: revision_development stage

Experiment E00238, 2026-11-11. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 5042 | yes |
| average net R | > 0.0 | -0.0563 | **no** |
| profit factor (net) | >= 1.1 | 0.859 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {'price scale': 71} | **no** |

```json
{
 "trades": 5042,
 "win_rate": 0.4433,
 "avg_r": 0.0014,
 "avg_r_net": -0.0563,
 "sum_r_net": -283.82,
 "profit_factor": 0.859,
 "max_drawdown_r": 420.55,
 "net_inr": -277460.68,
 "costs_inr": 281259.26,
 "avg_hold_days": 5.0,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 691,
   "avg_r_net": 0.1137
  },
  "2021": {
   "trades": 1042,
   "avg_r_net": -0.1056
  },
  "2022": {
   "trades": 872,
   "avg_r_net": -0.1292
  },
  "2023": {
   "trades": 821,
   "avg_r_net": 0.0562
  },
  "2024": {
   "trades": 1000,
   "avg_r_net": -0.1231
  },
  "2025": {
   "trades": 616,
   "avg_r_net": -0.1018
  }
 },
 "performance": {
  "trades": 5042,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -0.872,
  "sortino": -1.007,
  "recovery_factor": -0.675,
  "worst_trade_r": -3.9499,
  "tail_loss_5pct_r": -1.2613,
  "worst_month_r": -53.593,
  "round_trips_per_year": 944.9,
  "turnover_inr_per_year": 35297977.0,
  "cost_to_gross_profit": 0.1548,
  "cost_to_total_gross": 74.0433,
  "exposure": 0.9548,
  "avg_open_positions": 15.52,
  "max_consecutive_losses": 48,
  "positive_months": 0.3906,
  "monthly": {
   "2020-07": {
    "trades": 99,
    "sum_r_net": 29.992,
    "net_inr": 29104.1
   },
   "2020-08": {
    "trades": 138,
    "sum_r_net": 4.561,
    "net_inr": 4823.27
   },
   "2020-09": {
    "trades": 72,
    "sum_r_net": -11.388,
    "net_inr": -11193.95
   },
   "2020-10": {
    "trades": 83,
    "sum_r_net": 3.137,
    "net_inr": 3241.35
   },
   "2020-11": {
    "trades": 102,
    "sum_r_net": 36.397,
    "net_inr": 35916.7
   },
   "2020-12": {
    "trades": 186,
    "sum_r_net": 7.062,
    "net_inr": 6652.09
   },
   "2021-01": {
    "trades": 135,
    "sum_r_net": -53.593,
    "net_inr": -52965.4
   },
   "2021-02": {
    "trades": 99,
    "sum_r_net": -20.786,
    "net_inr": -20119.59
   },
   "2021-03": {
    "trades": 94,
    "sum_r_net": -13.735,
    "net_inr": -13647.02
   },
   "2021-04": {
    "trades": 41,
    "sum_r_net": 4.681,
    "net_inr": 4750.88
   },
   "2021-05": {
    "trades": 117,
    "sum_r_net": 20.895,
    "net_inr": 20825.24
   },
   "2021-06": {
    "trades": 128,
    "sum_r_net": 4.317,
    "net_inr": 3964.58
   },
   "2021-07": {
    "trades": 62,
    "sum_r_net": 3.573,
    "net_inr": 3665.48
   },
   "2021-08": {
    "trades": 69,
    "sum_r_net": -18.879,
    "net_inr": -18836.29
   },
   "2021-09": {
    "trades": 121,
    "sum_r_net": 1.934,
    "net_inr": 2332.64
   },
   "2021-10": {
    "trades": 94,
    "sum_r_net": 3.358,
    "net_inr": 3438.85
   },
   "2021-11": {
    "trades": 63,
    "sum_r_net": -25.433,
    "net_inr": -25292.69
   },
   "2021-12": {
    "trades": 28,
    "sum_r_net": -9.529,
    "net_inr": -9240.54
   },
   "2022-01": {
    "trades": 105,
    "sum_r_net": -39.024,
    "net_inr": -38217.74
   },
   "2022-02": {
    "trades": 36,
    "sum_r_net": -21.243,
    "net_inr": -20108.13
   },
   "2022-03": {
    "trades": 47,
    "sum_r_net": 3.634,
    "net_inr": 3529.66
   },
   "2022-04": {
    "trades": 171,
    "sum_r_net": 18.984,
    "net_inr": 18391.41
   },
   "2022-05": {
    "trades": 12,
    "sum_r_net": -8.408,
    "net_inr": -8192.2
   },
   "2022-06": {
    "trades": 54,
    "sum_r_net": -28.69,
    "net_inr": -28206.21
   },
   "2022-07": {
    "trades": 84,
    "sum_r_net": 9.633,
    "net_inr": 9271.2
   },
   "2022-08": {
    "trades": 133,
    "sum_r_net": -1.289,
    "net_inr": -1192.55
   },
   "2022-09": {
    "trades": 72,
    "sum_r_net": -20.937,
    "net_inr": -20317.88
   },
   "2022-10": {
    "trades": 30,
    "sum_r_net": -0.821,
    "net_inr": -663.53
   },
   "2022-11": {
    "trades": 76,
    "sum_r_net": -8.675,
    "net_inr": -7932.1
   },
   "2022-12": {
    "trades": 54,
    "sum_r_net": -13.786,
    "net_inr": -13111.63
   },
   "2023-01": {
    "trades": 33,
    "sum_r_net": -8.01,
    "net_inr": -7934.14
   },
   "2023-02": {
    "trades": 33,
    "sum_r_net": -10.056,
    "net_inr": -9642.29
   },
   "2023-03": {
    "trades": 33,
    "sum_r_net": -10.302,
    "net_inr": -10169.58
   },
   "2023-04": {
    "trades": 43,
    "sum_r_net": 16.446,
    "net_inr": 16213.08
   },
   "2023-05": {
    "trades": 107,
    "sum_r_net": 13.384,
    "net_inr": 13276.67
   },
   "2023-06": {
    "trades": 76,
    "sum_r_net": 16.152,
    "net_inr": 15990.84
   },
   "2023-07": {
    "trades": 80,
    "sum_r_net": 13.853,
    "net_inr": 13809.44
   },
   "2023-08": {
    "trades": 88,
    "sum_r_net": -0.419,
    "net_inr": -481.82
   },
   "2023-09": {
    "trades": 82,
    "sum_r_net": -27.081,
    "net_inr": -26404.63
   },
   "2023-10": {
    "trades": 31,
    "sum_r_net": -5.105,
    "net_inr": -4949.72
   },
   "2023-11": {
    "trades": 74,
    "sum_r_net": 27.369,
    "net_inr": 26655.54
   },
   "2023-12": {
    "trades": 122,
    "sum_r_net": 18.94,
    "net_inr": 18445.3
   },
   "2024-01": {
    "trades": 122,
    "sum_r_net": -6.048,
    "net_inr": -5336.33
   },
   "2024-02": {
    "trades": 102,
    "sum_r_net": -22.855,
    "net_inr": -22598.36
   },
   "2024-03": {
    "trades": 39,
    "sum_r_net": -15.24,
    "net_inr": -15012.63
   },
   "2024-04": {
    "trades": 146,
    "sum_r_net": 12.975,
    "net_inr": 11855.4
   },
   "2024-05": {
    "trades": 71,
    "sum_r_net": -9.433,
    "net_inr": -9191.79
   },
   "2024-06": {
    "trades": 105,
    "sum_r_net": -20.391,
    "net_inr": -20314.57
   },
   "2024-07": {
    "trades": 140,
    "sum_r_net": 14.137,
    "net_inr": 13130.76
   },
   "2024-08": {
    "trades": 43,
    "sum_r_net": -5.318,
    "net_inr": -5219.27
   },
   "2024-09": {
    "trades": 78,
    "sum_r_net": -4.582,
    "net_inr": -3412.64
   },
   "2024-10": {
    "trades": 42,
    "sum_r_net": -28.764,
    "net_inr": -27497.0
   },
   "2024-11": {
    "trades": 23,
    "sum_r_net": 4.035,
    "net_inr": 3679.03
   },
   "2024-12": {
    "trades": 105,
    "sum_r_net": -39.851,
    "net_inr": -40596.01
   },
   "2025-01": {
    "trades": 16,
    "sum_r_net": -9.06,
    "net_inr": -8425.92
   },
   "2025-02": {
    "trades": 26,
    "sum_r_net": -9.722,
    "net_inr": -9181.16
   },
   "2025-03": {
    "trades": 22,
    "sum_r_net": 12.725,
    "net_inr": 12204.85
   },
   "2025-04": {
    "trades": 100,
    "sum_r_net": -18.809,
    "net_inr": -18364.37
   },
   "2025-05": {
    "trades": 174,
    "sum_r_net": -34.622,
    "net_inr": -34638.58
   },
   "2025-06": {
    "trades": 101,
    "sum_r_net": 9.385,
    "net_inr": 9524.31
   },
   "2025-07": {
    "trades": 51,
    "sum_r_net": -9.495,
    "net_inr": -9578.29
   },
   "2025-08": {
    "trades": 13,
    "sum_r_net": -1.846,
    "net_inr": -1936.57
   },
   "2025-09": {
    "trades": 63,
    "sum_r_net": -2.019,
    "net_inr": -1959.52
   },
   "2025-10": {
    "trades": 53,
    "sum_r_net": -0.137,
    "net_inr": -70.71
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
  "checked": 5042,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 5042,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "bull_flag@1",
  "clean": false,
  "violations_total": 71,
  "by_test": {
   "price scale": 71
  },
  "shown": [
   {
    "test": "price scale",
    "where": "DCBBANK 2021-09-17",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-01-21",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-04-19",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "DCBBANK 2022-07-22",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2021-06-11",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2021-06-14",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2021-07-05",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2021-11-15",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2021-11-16",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2022-04-25",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "ELECON 2022-04-26",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2021-01-12",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAEL 2021-01-20",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2020-11-19",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2020-12-18",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-01-20",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-01-21",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GAIL 2021-03-04",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GOLDBETA 2024-04-22",
    "detail": "signal True on prices as given, False after the change"
   },
   {
    "test": "price scale",
    "where": "GOLDBETA 2025-09-16",
    "detail": "signal True on prices as given, False after the change"
   }
  ],
  "cuts": 764,
  "values_compared": 2461550,
  "engine_trades_compared": 55120
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
