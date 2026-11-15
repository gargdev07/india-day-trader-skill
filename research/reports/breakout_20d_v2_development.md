# breakout_20d@2: development stage

Experiment E00267, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 14107 | yes |
| average net R | > 0.0 | -0.051 | **no** |
| profit factor (net) | >= 1.1 | 0.884 | **no** |
| no survivorship gap | every security in the instrument master is a candidate | 0 | yes |
| fills realistic | every fill a price its bar traded, by its rule, within volume | 1 | **no** |
| costs reconcile | every trade re-priced by the independent reference: segment, orders, subtraction | 0 | yes |
| no look-ahead | 0 differences on data cut at the decision | {} | yes |

```json
{
 "trades": 14107,
 "win_rate": 0.4415,
 "avg_r": 0.0173,
 "avg_r_net": -0.051,
 "sum_r_net": -719.87,
 "profit_factor": 0.884,
 "max_drawdown_r": 931.15,
 "net_inr": -690017.02,
 "costs_inr": 930401.81,
 "avg_hold_days": 4.6,
 "data_ended": 1,
 "by_year": {
  "2020": {
   "trades": 1678,
   "avg_r_net": 0.0717
  },
  "2021": {
   "trades": 2683,
   "avg_r_net": -0.0147
  },
  "2022": {
   "trades": 2300,
   "avg_r_net": -0.086
  },
  "2023": {
   "trades": 2999,
   "avg_r_net": -0.0006
  },
  "2024": {
   "trades": 2602,
   "avg_r_net": -0.1299
  },
  "2025": {
   "trades": 1845,
   "avg_r_net": -0.1426
  }
 },
 "performance": {
  "trades": 14107,
  "period": [
   "2020-07-01",
   "2025-10-31"
  ],
  "sharpe": -1.163,
  "sortino": -1.378,
  "recovery_factor": -0.773,
  "worst_trade_r": -4.4258,
  "tail_loss_5pct_r": -1.2555,
  "worst_month_r": -64.422,
  "round_trips_per_year": 2643.7,
  "turnover_inr_per_year": 126198209.0,
  "cost_to_gross_profit": 0.1612,
  "cost_to_total_gross": 3.8705,
  "exposure": 0.9969,
  "avg_open_positions": 40.817,
  "max_consecutive_losses": 78,
  "positive_months": 0.2969,
  "monthly": {
   "2020-07": {
    "trades": 261,
    "sum_r_net": 12.79,
    "net_inr": 12508.68
   },
   "2020-08": {
    "trades": 346,
    "sum_r_net": 27.134,
    "net_inr": 27503.2
   },
   "2020-09": {
    "trades": 149,
    "sum_r_net": -38.165,
    "net_inr": -37740.38
   },
   "2020-10": {
    "trades": 187,
    "sum_r_net": -8.201,
    "net_inr": -9462.43
   },
   "2020-11": {
    "trades": 303,
    "sum_r_net": 85.626,
    "net_inr": 84444.0
   },
   "2020-12": {
    "trades": 365,
    "sum_r_net": 16.694,
    "net_inr": 16584.66
   },
   "2021-01": {
    "trades": 320,
    "sum_r_net": 4.812,
    "net_inr": 4089.6
   },
   "2021-02": {
    "trades": 219,
    "sum_r_net": 42.961,
    "net_inr": 42349.57
   },
   "2021-03": {
    "trades": 178,
    "sum_r_net": -16.575,
    "net_inr": -15728.62
   },
   "2021-04": {
    "trades": 161,
    "sum_r_net": 11.15,
    "net_inr": 11636.41
   },
   "2021-05": {
    "trades": 264,
    "sum_r_net": 30.823,
    "net_inr": 30634.51
   },
   "2021-06": {
    "trades": 313,
    "sum_r_net": 9.578,
    "net_inr": 11164.02
   },
   "2021-07": {
    "trades": 271,
    "sum_r_net": -4.635,
    "net_inr": -4383.63
   },
   "2021-08": {
    "trades": 191,
    "sum_r_net": -10.842,
    "net_inr": -11685.51
   },
   "2021-09": {
    "trades": 332,
    "sum_r_net": -17.774,
    "net_inr": -15784.83
   },
   "2021-10": {
    "trades": 246,
    "sum_r_net": -27.093,
    "net_inr": -26135.34
   },
   "2021-11": {
    "trades": 116,
    "sum_r_net": -20.501,
    "net_inr": -19589.09
   },
   "2021-12": {
    "trades": 86,
    "sum_r_net": -25.63,
    "net_inr": -25133.67
   },
   "2022-01": {
    "trades": 264,
    "sum_r_net": -2.348,
    "net_inr": -1549.91
   },
   "2022-02": {
    "trades": 82,
    "sum_r_net": -37.405,
    "net_inr": -35332.32
   },
   "2022-03": {
    "trades": 159,
    "sum_r_net": -23.618,
    "net_inr": -22171.94
   },
   "2022-04": {
    "trades": 278,
    "sum_r_net": -4.272,
    "net_inr": -3986.0
   },
   "2022-05": {
    "trades": 52,
    "sum_r_net": -23.808,
    "net_inr": -22934.84
   },
   "2022-06": {
    "trades": 81,
    "sum_r_net": -29.505,
    "net_inr": -28633.02
   },
   "2022-07": {
    "trades": 298,
    "sum_r_net": 54.619,
    "net_inr": 51762.33
   },
   "2022-08": {
    "trades": 356,
    "sum_r_net": -11.394,
    "net_inr": -11664.81
   },
   "2022-09": {
    "trades": 234,
    "sum_r_net": -23.362,
    "net_inr": -22841.17
   },
   "2022-10": {
    "trades": 95,
    "sum_r_net": -18.459,
    "net_inr": -13857.54
   },
   "2022-11": {
    "trades": 234,
    "sum_r_net": -15.206,
    "net_inr": -14491.02
   },
   "2022-12": {
    "trades": 206,
    "sum_r_net": -50.322,
    "net_inr": -49240.31
   },
   "2023-01": {
    "trades": 130,
    "sum_r_net": -48.716,
    "net_inr": -47724.56
   },
   "2023-02": {
    "trades": 116,
    "sum_r_net": -31.81,
    "net_inr": -30977.29
   },
   "2023-03": {
    "trades": 106,
    "sum_r_net": -30.922,
    "net_inr": -30720.68
   },
   "2023-04": {
    "trades": 190,
    "sum_r_net": 11.664,
    "net_inr": 12379.24
   },
   "2023-05": {
    "trades": 378,
    "sum_r_net": 62.235,
    "net_inr": 60777.34
   },
   "2023-06": {
    "trades": 354,
    "sum_r_net": 32.219,
    "net_inr": 32073.13
   },
   "2023-07": {
    "trades": 307,
    "sum_r_net": 0.83,
    "net_inr": 1731.01
   },
   "2023-08": {
    "trades": 252,
    "sum_r_net": -63.206,
    "net_inr": -61790.51
   },
   "2023-09": {
    "trades": 292,
    "sum_r_net": -21.299,
    "net_inr": -21011.76
   },
   "2023-10": {
    "trades": 137,
    "sum_r_net": -54.867,
    "net_inr": -52685.66
   },
   "2023-11": {
    "trades": 257,
    "sum_r_net": 44.955,
    "net_inr": 44342.81
   },
   "2023-12": {
    "trades": 410,
    "sum_r_net": 74.897,
    "net_inr": 72716.73
   },
   "2024-01": {
    "trades": 346,
    "sum_r_net": -13.257,
    "net_inr": -12752.43
   },
   "2024-02": {
    "trades": 273,
    "sum_r_net": -0.36,
    "net_inr": -1095.1
   },
   "2024-03": {
    "trades": 120,
    "sum_r_net": -45.462,
    "net_inr": -45171.38
   },
   "2024-04": {
    "trades": 243,
    "sum_r_net": 2.669,
    "net_inr": 2648.08
   },
   "2024-05": {
    "trades": 264,
    "sum_r_net": -33.225,
    "net_inr": -35214.68
   },
   "2024-06": {
    "trades": 262,
    "sum_r_net": -64.422,
    "net_inr": -63470.31
   },
   "2024-07": {
    "trades": 287,
    "sum_r_net": 9.329,
    "net_inr": 9163.69
   },
   "2024-08": {
    "trades": 172,
    "sum_r_net": -23.374,
    "net_inr": -23040.89
   },
   "2024-09": {
    "trades": 266,
    "sum_r_net": -31.645,
    "net_inr": -30108.58
   },
   "2024-10": {
    "trades": 115,
    "sum_r_net": -50.907,
    "net_inr": -48499.98
   },
   "2024-11": {
    "trades": 87,
    "sum_r_net": -47.207,
    "net_inr": -44874.88
   },
   "2024-12": {
    "trades": 233,
    "sum_r_net": -22.766,
    "net_inr": -23510.75
   },
   "2025-01": {
    "trades": 96,
    "sum_r_net": -53.185,
    "net_inr": -50396.49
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
    "trades": 245,
    "sum_r_net": -53.436,
    "net_inr": -51467.94
   },
   "2025-07": {
    "trades": 218,
    "sum_r_net": -57.042,
    "net_inr": -55855.16
   },
   "2025-08": {
    "trades": 113,
    "sum_r_net": -17.905,
    "net_inr": -18082.7
   },
   "2025-09": {
    "trades": 261,
    "sum_r_net": -4.665,
    "net_inr": -5496.99
   },
   "2025-10": {
    "trades": 211,
    "sum_r_net": -1.72,
    "net_inr": 2034.06
   }
  }
 },
 "skipped_entries": {
  "total": 327,
  "by_reason": {
   "below 1 share by risk or capital": 327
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
  "clean": false,
  "checked": 14107,
  "problems_total": 1,
  "by_problem": {
   "order larger than 1 % of the day's volume": 1
  },
  "shown": [
   {
    "symbol": "GOLDBETA",
    "entry_date": "2020-07-15",
    "problem": "order larger than 1 % of the day's volume",
    "side": "exit",
    "shares": 1079,
    "volume": 66800
   }
  ]
 },
 "cost_reconciliation": {
  "clean": true,
  "checked": 14107,
  "problems_total": 0,
  "by_problem": {},
  "shown": []
 },
 "look_ahead_audit": {
  "strategy": "breakout_20d@2",
  "clean": true,
  "violations_total": 0,
  "by_test": {},
  "shown": [],
  "cuts": 785,
  "values_compared": 2546624,
  "engine_trades_compared": 149214
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
