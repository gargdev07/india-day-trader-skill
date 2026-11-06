# rsi2_trend@1: revision_development stage

Experiment E00131, 2026-11-06. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 7727 | yes |
| average net R | > 0.0 | 0.0069 | yes |
| profit factor (net) | >= 1.1 | 1.037 | **no** |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 7727,
 "win_rate": 0.6229,
 "avg_r": 0.053,
 "avg_r_net": 0.0069,
 "sum_r_net": 53.39,
 "profit_factor": 1.037,
 "max_drawdown_r": 158.23,
 "net_inr": 57217.58,
 "costs_inr": 338740.66,
 "avg_hold_days": 5.1,
 "data_ended": 1,
 "by_year": {
  "2020": {
   "trades": 685,
   "avg_r_net": 0.1196
  },
  "2021": {
   "trades": 2014,
   "avg_r_net": 0.019
  },
  "2022": {
   "trades": 953,
   "avg_r_net": -0.0775
  },
  "2023": {
   "trades": 1405,
   "avg_r_net": 0.0419
  },
  "2024": {
   "trades": 1960,
   "avg_r_net": -0.0239
  },
  "2025": {
   "trades": 710,
   "avg_r_net": -0.0071
  }
 },
 "performance": {
  "trades": 7727,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": 0.162,
  "sortino": 0.217,
  "recovery_factor": 0.337,
  "worst_trade_r": -2.8968,
  "tail_loss_5pct_r": -1.0879,
  "worst_month_r": -57.704,
  "round_trips_per_year": 1448.1,
  "turnover_inr_per_year": 37306463.0,
  "cost_to_gross_profit": 0.2049,
  "cost_to_total_gross": 0.8555,
  "exposure": 0.8794,
  "avg_open_positions": 24.128,
  "max_consecutive_losses": 55,
  "positive_months": 0.5,
  "monthly": {
   "2020-07": {
    "trades": 23,
    "sum_r_net": 4.908,
    "net_inr": 4547.77
   },
   "2020-08": {
    "trades": 78,
    "sum_r_net": 4.336,
    "net_inr": 4190.33
   },
   "2020-09": {
    "trades": 189,
    "sum_r_net": 23.382,
    "net_inr": 22562.15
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
    "trades": 159,
    "sum_r_net": -8.847,
    "net_inr": -8338.34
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
    "trades": 135,
    "sum_r_net": 9.306,
    "net_inr": 9083.03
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
    "sum_r_net": 25.546,
    "net_inr": 24554.34
   },
   "2021-10": {
    "trades": 180,
    "sum_r_net": -0.05,
    "net_inr": 417.59
   },
   "2021-11": {
    "trades": 170,
    "sum_r_net": -46.986,
    "net_inr": -43862.45
   },
   "2021-12": {
    "trades": 197,
    "sum_r_net": 6.515,
    "net_inr": 5884.45
   },
   "2022-01": {
    "trades": 112,
    "sum_r_net": -30.826,
    "net_inr": -28718.83
   },
   "2022-02": {
    "trades": 176,
    "sum_r_net": -2.956,
    "net_inr": -3237.9
   },
   "2022-03": {
    "trades": 33,
    "sum_r_net": -1.729,
    "net_inr": -1662.18
   },
   "2022-04": {
    "trades": 63,
    "sum_r_net": -13.906,
    "net_inr": -12816.91
   },
   "2022-05": {
    "trades": 10,
    "sum_r_net": -8.382,
    "net_inr": -8215.22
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
    "trades": 56,
    "sum_r_net": 11.773,
    "net_inr": 11240.89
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
    "sum_r_net": -4.212,
    "net_inr": -4588.4
   },
   "2023-01": {
    "trades": 113,
    "sum_r_net": -23.821,
    "net_inr": -22760.37
   },
   "2023-02": {
    "trades": 131,
    "sum_r_net": -6.795,
    "net_inr": -6577.98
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
    "trades": 109,
    "sum_r_net": 17.489,
    "net_inr": 16861.1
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
    "trades": 131,
    "sum_r_net": 16.219,
    "net_inr": 15580.86
   },
   "2024-03": {
    "trades": 242,
    "sum_r_net": -37.144,
    "net_inr": -36865.98
   },
   "2024-04": {
    "trades": 133,
    "sum_r_net": 8.358,
    "net_inr": 8992.67
   },
   "2024-05": {
    "trades": 150,
    "sum_r_net": -4.98,
    "net_inr": -5514.98
   },
   "2024-06": {
    "trades": 137,
    "sum_r_net": 32.864,
    "net_inr": 31857.31
   },
   "2024-07": {
    "trades": 189,
    "sum_r_net": 10.72,
    "net_inr": 10853.92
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
    "sum_r_net": -57.704,
    "net_inr": -53864.07
   },
   "2024-11": {
    "trades": 107,
    "sum_r_net": -7.442,
    "net_inr": -7510.22
   },
   "2024-12": {
    "trades": 82,
    "sum_r_net": -28.59,
    "net_inr": -26641.62
   },
   "2025-01": {
    "trades": 5,
    "sum_r_net": -1.741,
    "net_inr": -1481.15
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
    "trades": 2,
    "sum_r_net": 1.151,
    "net_inr": 1142.44
   },
   "2025-05": {
    "trades": 47,
    "sum_r_net": 1.806,
    "net_inr": 2012.51
   },
   "2025-06": {
    "trades": 94,
    "sum_r_net": 7.815,
    "net_inr": 7747.04
   },
   "2025-07": {
    "trades": 174,
    "sum_r_net": -14.476,
    "net_inr": -13871.87
   },
   "2025-08": {
    "trades": 111,
    "sum_r_net": -4.459,
    "net_inr": -4888.01
   },
   "2025-09": {
    "trades": 140,
    "sum_r_net": -3.694,
    "net_inr": -3375.64
   },
   "2025-10": {
    "trades": 141,
    "sum_r_net": 7.919,
    "net_inr": 7278.79
   }
  }
 },
 "look_ahead_audit": {
  "strategy": "rsi2_trend@1",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 2026,
  "values_compared": 6240017,
  "engine_trades_compared": 84582
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
- Data revision: the same rules on corrected data. Its status does not change.
