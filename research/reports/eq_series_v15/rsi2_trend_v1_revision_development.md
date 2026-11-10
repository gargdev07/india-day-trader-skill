# rsi2_trend@1: revision_development stage

Experiment E00253, 2026-11-11. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 7709 | yes |
| average net R | > 0.0 | 0.0065 | yes |
| profit factor (net) | >= 1.1 | 1.035 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 0 | yes |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 7709,
 "win_rate": 0.6226,
 "avg_r": 0.0526,
 "avg_r_net": 0.0065,
 "sum_r_net": 50.0,
 "profit_factor": 1.035,
 "max_drawdown_r": 153.71,
 "net_inr": 53932.69,
 "costs_inr": 338154.46,
 "avg_hold_days": 5.1,
 "data_ended": 1,
 "by_year": {
  "2020": {
   "trades": 684,
   "avg_r_net": 0.1197
  },
  "2021": {
   "trades": 2015,
   "avg_r_net": 0.0174
  },
  "2022": {
   "trades": 948,
   "avg_r_net": -0.0756
  },
  "2023": {
   "trades": 1402,
   "avg_r_net": 0.0436
  },
  "2024": {
   "trades": 1960,
   "avg_r_net": -0.0238
  },
  "2025": {
   "trades": 700,
   "avg_r_net": -0.0137
  }
 },
 "performance": {
  "trades": 7709,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.152,
  "sortino": 0.203,
  "recovery_factor": 0.325,
  "worst_trade_r": -2.8968,
  "tail_loss_5pct_r": -1.0869,
  "worst_month_r": -56.89,
  "round_trips_per_year": 1444.7,
  "turnover_inr_per_year": 37254186.0,
  "cost_to_gross_profit": 0.2056,
  "cost_to_total_gross": 0.8624,
  "exposure": 0.8789,
  "avg_open_positions": 23.946,
  "max_consecutive_losses": 55,
  "positive_months": 0.5,
  "monthly": {
   "2020-07": {
    "trades": 22,
    "sum_r_net": 4.538,
    "net_inr": 4216.16
   },
   "2020-08": {
    "trades": 79,
    "sum_r_net": 4.421,
    "net_inr": 4271.75
   },
   "2020-09": {
    "trades": 189,
    "sum_r_net": 23.454,
    "net_inr": 22634.43
   },
   "2020-10": {
    "trades": 113,
    "sum_r_net": -2.375,
    "net_inr": -2486.32
   },
   "2020-11": {
    "trades": 100,
    "sum_r_net": 15.433,
    "net_inr": 14708.17
   },
   "2020-12": {
    "trades": 172,
    "sum_r_net": 34.531,
    "net_inr": 33652.53
   },
   "2021-01": {
    "trades": 158,
    "sum_r_net": -8.74,
    "net_inr": -8231.49
   },
   "2021-02": {
    "trades": 225,
    "sum_r_net": 28.232,
    "net_inr": 27265.3
   },
   "2021-03": {
    "trades": 202,
    "sum_r_net": -1.108,
    "net_inr": -1444.4
   },
   "2021-04": {
    "trades": 152,
    "sum_r_net": 11.056,
    "net_inr": 10317.36
   },
   "2021-05": {
    "trades": 104,
    "sum_r_net": 15.32,
    "net_inr": 14533.01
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
    "trades": 112,
    "sum_r_net": 21.402,
    "net_inr": 20423.18
   },
   "2021-10": {
    "trades": 181,
    "sum_r_net": -0.564,
    "net_inr": -45.94
   },
   "2021-11": {
    "trades": 170,
    "sum_r_net": -46.986,
    "net_inr": -43862.45
   },
   "2021-12": {
    "trades": 196,
    "sum_r_net": 7.743,
    "net_inr": 6991.44
   },
   "2022-01": {
    "trades": 112,
    "sum_r_net": -30.802,
    "net_inr": -28696.85
   },
   "2022-02": {
    "trades": 175,
    "sum_r_net": -2.099,
    "net_inr": -2336.61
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
    "trades": 54,
    "sum_r_net": 13.134,
    "net_inr": 12597.52
   },
   "2022-09": {
    "trades": 112,
    "sum_r_net": -15.385,
    "net_inr": -14771.27
   },
   "2022-10": {
    "trades": 87,
    "sum_r_net": 0.097,
    "net_inr": 836.13
   },
   "2022-11": {
    "trades": 122,
    "sum_r_net": -4.039,
    "net_inr": -3187.83
   },
   "2022-12": {
    "trades": 177,
    "sum_r_net": -4.077,
    "net_inr": -4453.39
   },
   "2023-01": {
    "trades": 112,
    "sum_r_net": -23.599,
    "net_inr": -22537.9
   },
   "2023-02": {
    "trades": 130,
    "sum_r_net": -5.673,
    "net_inr": -5456.72
   },
   "2023-03": {
    "trades": 48,
    "sum_r_net": -4.277,
    "net_inr": -4016.12
   },
   "2023-04": {
    "trades": 28,
    "sum_r_net": 4.085,
    "net_inr": 4032.48
   },
   "2023-05": {
    "trades": 84,
    "sum_r_net": 5.169,
    "net_inr": 5516.93
   },
   "2023-06": {
    "trades": 108,
    "sum_r_net": 18.718,
    "net_inr": 18087.5
   },
   "2023-07": {
    "trades": 109,
    "sum_r_net": 15.541,
    "net_inr": 15131.05
   },
   "2023-08": {
    "trades": 190,
    "sum_r_net": 10.888,
    "net_inr": 11141.06
   },
   "2023-09": {
    "trades": 125,
    "sum_r_net": 17.463,
    "net_inr": 17251.43
   },
   "2023-10": {
    "trades": 240,
    "sum_r_net": -32.636,
    "net_inr": -31119.59
   },
   "2023-11": {
    "trades": 104,
    "sum_r_net": 17.402,
    "net_inr": 16759.53
   },
   "2023-12": {
    "trades": 124,
    "sum_r_net": 36.242,
    "net_inr": 34926.65
   },
   "2024-01": {
    "trades": 151,
    "sum_r_net": 6.374,
    "net_inr": 7543.29
   },
   "2024-02": {
    "trades": 132,
    "sum_r_net": 17.027,
    "net_inr": 16372.42
   },
   "2024-03": {
    "trades": 243,
    "sum_r_net": -38.001,
    "net_inr": -37715.41
   },
   "2024-04": {
    "trades": 133,
    "sum_r_net": 8.358,
    "net_inr": 8992.67
   },
   "2024-05": {
    "trades": 151,
    "sum_r_net": -5.459,
    "net_inr": -5982.58
   },
   "2024-06": {
    "trades": 138,
    "sum_r_net": 33.221,
    "net_inr": 32201.91
   },
   "2024-07": {
    "trades": 190,
    "sum_r_net": 10.706,
    "net_inr": 10840.16
   },
   "2024-08": {
    "trades": 202,
    "sum_r_net": 15.335,
    "net_inr": 13850.79
   },
   "2024-09": {
    "trades": 190,
    "sum_r_net": -1.418,
    "net_inr": -1979.55
   },
   "2024-10": {
    "trades": 252,
    "sum_r_net": -56.89,
    "net_inr": -53054.78
   },
   "2024-11": {
    "trades": 104,
    "sum_r_net": -7.579,
    "net_inr": -7639.84
   },
   "2024-12": {
    "trades": 81,
    "sum_r_net": -28.767,
    "net_inr": -26817.62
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
    "sum_r_net": 1.67,
    "net_inr": 1878.28
   },
   "2025-06": {
    "trades": 92,
    "sum_r_net": 8.684,
    "net_inr": 8613.6
   },
   "2025-07": {
    "trades": 171,
    "sum_r_net": -15.557,
    "net_inr": -14944.87
   },
   "2025-08": {
    "trades": 110,
    "sum_r_net": -6.264,
    "net_inr": -6630.54
   },
   "2025-09": {
    "trades": 138,
    "sum_r_net": -4.999,
    "net_inr": -4647.51
   },
   "2025-10": {
    "trades": 141,
    "sum_r_net": 7.919,
    "net_inr": 7278.79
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
  "checked": 7709,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 7709,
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
  "cuts": 2044,
  "values_compared": 6359961,
  "engine_trades_compared": 84506
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
