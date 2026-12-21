# rsi2_trend@1: revision_development stage

Experiment E00534, 2026-12-14. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 7762 | yes |
| average net R | > 0.0 | 0.0081 | yes |
| profit factor (net) | >= 1.1 | 1.043 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 7762,
 "win_rate": 0.6239,
 "avg_r": 0.0541,
 "avg_r_net": 0.0081,
 "sum_r_net": 62.49,
 "profit_factor": 1.043,
 "max_drawdown_r": 155.99,
 "net_inr": 66616.2,
 "costs_inr": 339537.58,
 "avg_hold_days": 5.1,
 "data_ended": 1,
 "by_year": {
  "2020": {
   "trades": 699,
   "avg_r_net": 0.1247
  },
  "2021": {
   "trades": 2027,
   "avg_r_net": 0.0177
  },
  "2022": {
   "trades": 949,
   "avg_r_net": -0.0777
  },
  "2023": {
   "trades": 1412,
   "avg_r_net": 0.045
  },
  "2024": {
   "trades": 1976,
   "avg_r_net": -0.0229
  },
  "2025": {
   "trades": 699,
   "avg_r_net": -0.0073
  }
 },
 "performance": {
  "trades": 7762,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.188,
  "sortino": 0.254,
  "recovery_factor": 0.401,
  "worst_trade_r": -2.8968,
  "tail_loss_5pct_r": -1.0847,
  "worst_month_r": -56.89,
  "round_trips_per_year": 1454.6,
  "turnover_inr_per_year": 37348047.0,
  "cost_to_gross_profit": 0.2051,
  "cost_to_total_gross": 0.836,
  "exposure": 0.8789,
  "avg_open_positions": 24.114,
  "max_consecutive_losses": 56,
  "positive_months": 0.5,
  "monthly": {
   "2020-07": {
    "trades": 22,
    "sum_r_net": 4.538,
    "net_inr": 4216.16
   },
   "2020-08": {
    "trades": 80,
    "sum_r_net": 5.277,
    "net_inr": 5130.44
   },
   "2020-09": {
    "trades": 194,
    "sum_r_net": 25.02,
    "net_inr": 24215.16
   },
   "2020-10": {
    "trades": 117,
    "sum_r_net": -2.229,
    "net_inr": -2298.5
   },
   "2020-11": {
    "trades": 103,
    "sum_r_net": 15.756,
    "net_inr": 14996.51
   },
   "2020-12": {
    "trades": 174,
    "sum_r_net": 36.971,
    "net_inr": 36101.88
   },
   "2021-01": {
    "trades": 158,
    "sum_r_net": -7.829,
    "net_inr": -7325.25
   },
   "2021-02": {
    "trades": 230,
    "sum_r_net": 28.768,
    "net_inr": 27812.49
   },
   "2021-03": {
    "trades": 202,
    "sum_r_net": -1.108,
    "net_inr": -1417.35
   },
   "2021-04": {
    "trades": 154,
    "sum_r_net": 11.152,
    "net_inr": 10412.81
   },
   "2021-05": {
    "trades": 107,
    "sum_r_net": 15.242,
    "net_inr": 14494.15
   },
   "2021-06": {
    "trades": 136,
    "sum_r_net": 9.544,
    "net_inr": 9320.42
   },
   "2021-07": {
    "trades": 170,
    "sum_r_net": 4.949,
    "net_inr": 3761.01
   },
   "2021-08": {
    "trades": 213,
    "sum_r_net": -4.859,
    "net_inr": -5019.13
   },
   "2021-09": {
    "trades": 113,
    "sum_r_net": 21.718,
    "net_inr": 20710.4
   },
   "2021-10": {
    "trades": 182,
    "sum_r_net": -1.588,
    "net_inr": -1029.74
   },
   "2021-11": {
    "trades": 170,
    "sum_r_net": -46.986,
    "net_inr": -43862.45
   },
   "2021-12": {
    "trades": 196,
    "sum_r_net": 7.744,
    "net_inr": 7021.37
   },
   "2022-01": {
    "trades": 112,
    "sum_r_net": -30.801,
    "net_inr": -28754.92
   },
   "2022-02": {
    "trades": 175,
    "sum_r_net": -2.098,
    "net_inr": -2329.05
   },
   "2022-03": {
    "trades": 31,
    "sum_r_net": -1.992,
    "net_inr": -1940.5
   },
   "2022-04": {
    "trades": 64,
    "sum_r_net": -13.95,
    "net_inr": -12860.66
   },
   "2022-05": {
    "trades": 10,
    "sum_r_net": -8.503,
    "net_inr": -8336.92
   },
   "2022-06": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-07": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2022-08": {
    "trades": 55,
    "sum_r_net": 13.035,
    "net_inr": 12511.14
   },
   "2022-09": {
    "trades": 110,
    "sum_r_net": -14.229,
    "net_inr": -13617.36
   },
   "2022-10": {
    "trades": 89,
    "sum_r_net": 0.094,
    "net_inr": 833.09
   },
   "2022-11": {
    "trades": 122,
    "sum_r_net": -4.127,
    "net_inr": -3275.38
   },
   "2022-12": {
    "trades": 177,
    "sum_r_net": -7.066,
    "net_inr": -7449.52
   },
   "2023-01": {
    "trades": 112,
    "sum_r_net": -23.599,
    "net_inr": -22537.9
   },
   "2023-02": {
    "trades": 131,
    "sum_r_net": -5.12,
    "net_inr": -4905.4
   },
   "2023-03": {
    "trades": 49,
    "sum_r_net": -4.072,
    "net_inr": -3811.48
   },
   "2023-04": {
    "trades": 28,
    "sum_r_net": 4.085,
    "net_inr": 4032.48
   },
   "2023-05": {
    "trades": 85,
    "sum_r_net": 5.186,
    "net_inr": 5533.61
   },
   "2023-06": {
    "trades": 109,
    "sum_r_net": 18.8,
    "net_inr": 18168.15
   },
   "2023-07": {
    "trades": 111,
    "sum_r_net": 16.141,
    "net_inr": 15688.12
   },
   "2023-08": {
    "trades": 191,
    "sum_r_net": 11.214,
    "net_inr": 11461.78
   },
   "2023-09": {
    "trades": 126,
    "sum_r_net": 17.701,
    "net_inr": 17488.57
   },
   "2023-10": {
    "trades": 240,
    "sum_r_net": -32.634,
    "net_inr": -31178.28
   },
   "2023-11": {
    "trades": 104,
    "sum_r_net": 17.402,
    "net_inr": 16759.53
   },
   "2023-12": {
    "trades": 126,
    "sum_r_net": 36.592,
    "net_inr": 35274.17
   },
   "2024-01": {
    "trades": 152,
    "sum_r_net": 5.525,
    "net_inr": 6756.56
   },
   "2024-02": {
    "trades": 133,
    "sum_r_net": 17.439,
    "net_inr": 16759.15
   },
   "2024-03": {
    "trades": 244,
    "sum_r_net": -39.008,
    "net_inr": -38696.1
   },
   "2024-04": {
    "trades": 134,
    "sum_r_net": 8.101,
    "net_inr": 8742.36
   },
   "2024-05": {
    "trades": 153,
    "sum_r_net": -4.865,
    "net_inr": -5389.81
   },
   "2024-06": {
    "trades": 140,
    "sum_r_net": 33.611,
    "net_inr": 32549.57
   },
   "2024-07": {
    "trades": 192,
    "sum_r_net": 11.445,
    "net_inr": 11562.08
   },
   "2024-08": {
    "trades": 204,
    "sum_r_net": 16.246,
    "net_inr": 14755.85
   },
   "2024-09": {
    "trades": 191,
    "sum_r_net": -1.074,
    "net_inr": -1624.83
   },
   "2024-10": {
    "trades": 252,
    "sum_r_net": -56.89,
    "net_inr": -53054.78
   },
   "2024-11": {
    "trades": 106,
    "sum_r_net": -7.933,
    "net_inr": -7989.73
   },
   "2024-12": {
    "trades": 82,
    "sum_r_net": -28.109,
    "net_inr": -26122.3
   },
   "2025-01": {
    "trades": 3,
    "sum_r_net": -2.095,
    "net_inr": -1834.01
   },
   "2025-02": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-03": {
    "trades": 0,
    "sum_r_net": 0.0,
    "net_inr": 0.0
   },
   "2025-04": {
    "trades": 1,
    "sum_r_net": 0.042,
    "net_inr": 36.54
   },
   "2025-05": {
    "trades": 46,
    "sum_r_net": 2.004,
    "net_inr": 2210.13
   },
   "2025-06": {
    "trades": 92,
    "sum_r_net": 9.242,
    "net_inr": 9219.08
   },
   "2025-07": {
    "trades": 170,
    "sum_r_net": -15.137,
    "net_inr": -14519.52
   },
   "2025-08": {
    "trades": 106,
    "sum_r_net": -5.607,
    "net_inr": -5977.96
   },
   "2025-09": {
    "trades": 139,
    "sum_r_net": -4.65,
    "net_inr": -4331.78
   },
   "2025-10": {
    "trades": 144,
    "sum_r_net": 10.07,
    "net_inr": 9572.05
   }
  }
 },
 "skipped_entries": {
  "total": 288,
  "by_reason": {
   "below 1 share by risk or capital": 288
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
  "checked": 7762,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 7762,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "rsi2_trend@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 1926,
  "values_compared": 5847238,
  "engine_trades_compared": 85176
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
