# residual_momentum@1: revision_validation stage

Experiment E00531, 2026-12-13. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0259 | yes |
| costs x2.0 | avg net R > 0 | 0.081 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.1051 | yes |
| walk-forward out of sample | avg net R > 0 | 0.0854 | yes |
| positive years (base rules) | >= 3 of 5 | 3 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.8929 | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.0774, 'next100': 0.1781} | yes |
| without the 5 best stocks | avg net R > 0 | 0.0738 | yes |

```json
{
 "base": {
  "trades": 507,
  "win_rate": 0.5247,
  "avg_r": 0.1635,
  "avg_r_net": 0.1223,
  "sum_r_net": 62.0,
  "profit_factor": 1.398,
  "max_drawdown_r": 20.03,
  "net_inr": 59683.09,
  "costs_inr": 19660.09,
  "avg_hold_days": 26.1,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.5727
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.1254
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.0653
   },
   "2023": {
    "trades": 107,
    "avg_r_net": 0.3102
   },
   "2024": {
    "trades": 116,
    "avg_r_net": -0.0991
   },
   "2025": {
    "trades": 47,
    "avg_r_net": 0.0388
   }
  },
  "performance": {
   "trades": 507,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 0.872,
   "sortino": 1.722,
   "recovery_factor": 3.096,
   "worst_trade_r": -2.2249,
   "tail_loss_5pct_r": -1.128,
   "worst_month_r": -7.796,
   "round_trips_per_year": 95.0,
   "turnover_inr_per_year": 2029386.0,
   "cost_to_gross_profit": 0.0901,
   "cost_to_total_gross": 0.2478,
   "exposure": 0.8014,
   "avg_open_positions": 7.06,
   "max_consecutive_losses": 16,
   "positive_months": 0.4531,
   "monthly": {
    "2020-07": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2020-08": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2020-09": {
     "trades": 10,
     "sum_r_net": 6.133,
     "net_inr": 6019.8
    },
    "2020-10": {
     "trades": 10,
     "sum_r_net": 6.014,
     "net_inr": 5844.92
    },
    "2020-11": {
     "trades": 9,
     "sum_r_net": -3.513,
     "net_inr": -3419.42
    },
    "2020-12": {
     "trades": 11,
     "sum_r_net": 12.783,
     "net_inr": 11941.27
    },
    "2021-01": {
     "trades": 10,
     "sum_r_net": 5.607,
     "net_inr": 5390.85
    },
    "2021-02": {
     "trades": 8,
     "sum_r_net": -0.247,
     "net_inr": -346.48
    },
    "2021-03": {
     "trades": 12,
     "sum_r_net": 2.095,
     "net_inr": 2116.38
    },
    "2021-04": {
     "trades": 8,
     "sum_r_net": 2.982,
     "net_inr": 2931.04
    },
    "2021-05": {
     "trades": 11,
     "sum_r_net": -0.934,
     "net_inr": -1226.37
    },
    "2021-06": {
     "trades": 9,
     "sum_r_net": 3.91,
     "net_inr": 3636.39
    },
    "2021-07": {
     "trades": 10,
     "sum_r_net": 5.924,
     "net_inr": 5581.05
    },
    "2021-08": {
     "trades": 16,
     "sum_r_net": -6.578,
     "net_inr": -6405.69
    },
    "2021-09": {
     "trades": 4,
     "sum_r_net": 4.113,
     "net_inr": 3850.88
    },
    "2021-10": {
     "trades": 11,
     "sum_r_net": -0.895,
     "net_inr": -962.81
    },
    "2021-11": {
     "trades": 11,
     "sum_r_net": -0.768,
     "net_inr": -778.03
    },
    "2021-12": {
     "trades": 9,
     "sum_r_net": -0.077,
     "net_inr": 23.4
    },
    "2022-01": {
     "trades": 10,
     "sum_r_net": 5.389,
     "net_inr": 5353.36
    },
    "2022-02": {
     "trades": 11,
     "sum_r_net": 4.01,
     "net_inr": 3987.89
    },
    "2022-03": {
     "trades": 7,
     "sum_r_net": -3.063,
     "net_inr": -2714.23
    },
    "2022-04": {
     "trades": 5,
     "sum_r_net": -5.39,
     "net_inr": -5216.95
    },
    "2022-05": {
     "trades": 5,
     "sum_r_net": 0.799,
     "net_inr": 812.54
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
     "trades": 1,
     "sum_r_net": -1.042,
     "net_inr": -1041.27
    },
    "2022-09": {
     "trades": 11,
     "sum_r_net": 1.547,
     "net_inr": 1549.64
    },
    "2022-10": {
     "trades": 8,
     "sum_r_net": 2.069,
     "net_inr": 2143.26
    },
    "2022-11": {
     "trades": 2,
     "sum_r_net": -2.096,
     "net_inr": -2007.17
    },
    "2022-12": {
     "trades": 14,
     "sum_r_net": 0.082,
     "net_inr": 774.21
    },
    "2023-01": {
     "trades": 6,
     "sum_r_net": -2.455,
     "net_inr": -2371.14
    },
    "2023-02": {
     "trades": 8,
     "sum_r_net": -0.064,
     "net_inr": -76.54
    },
    "2023-03": {
     "trades": 13,
     "sum_r_net": -1.708,
     "net_inr": -1701.81
    },
    "2023-04": {
     "trades": 6,
     "sum_r_net": 2.192,
     "net_inr": 2172.35
    },
    "2023-05": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2023-06": {
     "trades": 9,
     "sum_r_net": 9.405,
     "net_inr": 9069.49
    },
    "2023-07": {
     "trades": 10,
     "sum_r_net": 9.587,
     "net_inr": 9270.3
    },
    "2023-08": {
     "trades": 14,
     "sum_r_net": -3.07,
     "net_inr": -2676.73
    },
    "2023-09": {
     "trades": 5,
     "sum_r_net": 0.955,
     "net_inr": 971.0
    },
    "2023-10": {
     "trades": 12,
     "sum_r_net": 2.042,
     "net_inr": 1954.04
    },
    "2023-11": {
     "trades": 8,
     "sum_r_net": 3.659,
     "net_inr": 3418.7
    },
    "2023-12": {
     "trades": 12,
     "sum_r_net": 4.769,
     "net_inr": 4539.33
    },
    "2024-01": {
     "trades": 10,
     "sum_r_net": 5.41,
     "net_inr": 5395.97
    },
    "2024-02": {
     "trades": 8,
     "sum_r_net": 6.115,
     "net_inr": 5935.63
    },
    "2024-03": {
     "trades": 16,
     "sum_r_net": -4.867,
     "net_inr": -4846.33
    },
    "2024-04": {
     "trades": 5,
     "sum_r_net": -1.503,
     "net_inr": -1479.98
    },
    "2024-05": {
     "trades": 14,
     "sum_r_net": -1.595,
     "net_inr": -1350.09
    },
    "2024-06": {
     "trades": 11,
     "sum_r_net": -7.796,
     "net_inr": -7557.81
    },
    "2024-07": {
     "trades": 4,
     "sum_r_net": 0.843,
     "net_inr": 758.72
    },
    "2024-08": {
     "trades": 11,
     "sum_r_net": 5.639,
     "net_inr": 5133.04
    },
    "2024-09": {
     "trades": 7,
     "sum_r_net": -0.266,
     "net_inr": -224.38
    },
    "2024-10": {
     "trades": 16,
     "sum_r_net": -2.791,
     "net_inr": -3315.14
    },
    "2024-11": {
     "trades": 8,
     "sum_r_net": -4.484,
     "net_inr": -3958.91
    },
    "2024-12": {
     "trades": 7,
     "sum_r_net": -1.796,
     "net_inr": -1650.81
    },
    "2025-01": {
     "trades": 7,
     "sum_r_net": 3.098,
     "net_inr": 2840.82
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
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2025-05": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2025-06": {
     "trades": 11,
     "sum_r_net": -0.826,
     "net_inr": -954.22
    },
    "2025-07": {
     "trades": 13,
     "sum_r_net": 3.584,
     "net_inr": 3483.5
    },
    "2025-08": {
     "trades": 6,
     "sum_r_net": -0.05,
     "net_inr": -59.34
    },
    "2025-09": {
     "trades": 10,
     "sum_r_net": -1.312,
     "net_inr": -1306.95
    },
    "2025-10": {
     "trades": 7,
     "sum_r_net": 0.431,
     "net_inr": 431.92
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.1223,
  "lower": 0.0259,
  "upper": 0.224,
  "p_le_0": 0.018,
  "blocks": 55
 },
 "stress_costs": {
  "trades": 507,
  "win_rate": 0.5069,
  "avg_r": 0.1635,
  "avg_r_net": 0.081,
  "sum_r_net": 41.07,
  "profit_factor": 1.248,
  "max_drawdown_r": 23.44,
  "net_inr": 40023.0,
  "costs_inr": 39320.18,
  "avg_hold_days": 26.1,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.5349
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.0872
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.1085
   },
   "2023": {
    "trades": 107,
    "avg_r_net": 0.2653
   },
   "2024": {
    "trades": 116,
    "avg_r_net": -0.1386
   },
   "2025": {
    "trades": 47,
    "avg_r_net": -0.007
   }
  }
 },
 "stress_slippage": {
  "trades": 507,
  "win_rate": 0.5148,
  "avg_r": 0.1462,
  "avg_r_net": 0.1051,
  "sum_r_net": 53.3,
  "profit_factor": 1.337,
  "max_drawdown_r": 21.26,
  "net_inr": 51361.8,
  "costs_inr": 19557.59,
  "avg_hold_days": 26.1,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.5543
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.111
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.0816
   },
   "2023": {
    "trades": 107,
    "avg_r_net": 0.2887
   },
   "2024": {
    "trades": 116,
    "avg_r_net": -0.1143
   },
   "2025": {
    "trades": 47,
    "avg_r_net": 0.0197
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 507,
  "win_rate": 0.5069,
  "avg_r": 0.122,
  "avg_r_net": 0.0812,
  "sum_r_net": 41.18,
  "profit_factor": 1.255,
  "max_drawdown_r": 22.95,
  "net_inr": 40414.85,
  "costs_inr": 19399.16,
  "avg_hold_days": 26.1,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.5293
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.0907
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.1044
   },
   "2023": {
    "trades": 107,
    "avg_r_net": 0.2586
   },
   "2024": {
    "trades": 116,
    "avg_r_net": -0.1353
   },
   "2025": {
    "trades": 47,
    "avg_r_net": -0.0071
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "lookback=189,top=12",
   "2022": "lookback=189,top=12",
   "2023": "lookback=189,top=12",
   "2024": "lookback=189,top=12",
   "2025": "lookback=189,top=12"
  },
  "oos": {
   "trades": 551,
   "win_rate": 0.5082,
   "avg_r": 0.1273,
   "avg_r_net": 0.0854,
   "sum_r_net": 47.07,
   "profit_factor": 1.26,
   "max_drawdown_r": 23.41,
   "net_inr": 45583.64,
   "costs_inr": 21650.87,
   "avg_hold_days": 26.1,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 143,
     "avg_r_net": 0.157
    },
    "2022": {
     "trades": 83,
     "avg_r_net": -0.0565
    },
    "2023": {
     "trades": 129,
     "avg_r_net": 0.3879
    },
    "2024": {
     "trades": 140,
     "avg_r_net": -0.1319
    },
    "2025": {
     "trades": 56,
     "avg_r_net": -0.0405
    }
   }
  },
  "base_by_year": {
   "2021": 0.1254,
   "2022": -0.0653,
   "2023": 0.3102,
   "2024": -0.0991,
   "2025": 0.0388
  },
  "eligible_training_trades": {
   "2021": {
    "base": 40,
    "lookback=189,top=8": 31,
    "lookback=189": 40,
    "lookback=189,top=12": 48,
    "top=8": 32,
    "top=12": 48,
    "lookback=315,top=8": 32,
    "lookback=315": 40,
    "lookback=315,top=12": 48
   },
   "2022": {
    "base": 159,
    "lookback=189,top=8": 127,
    "lookback=189": 160,
    "lookback=189,top=12": 191,
    "top=8": 127,
    "top=12": 190,
    "lookback=315,top=8": 126,
    "lookback=315": 157,
    "lookback=315,top=12": 189
   },
   "2023": {
    "base": 233,
    "lookback=189,top=8": 186,
    "lookback=189": 233,
    "lookback=189,top=12": 280,
    "top=8": 186,
    "top=12": 279,
    "lookback=315,top=8": 185,
    "lookback=315": 230,
    "lookback=315,top=12": 278
   },
   "2024": {
    "base": 336,
    "lookback=189,top=8": 269,
    "lookback=189": 337,
    "lookback=189,top=12": 404,
    "top=8": 270,
    "top=12": 403,
    "lookback=315,top=8": 267,
    "lookback=315": 333,
    "lookback=315,top=12": 400
   },
   "2025": {
    "base": 453,
    "lookback=189,top=8": 361,
    "lookback=189": 454,
    "lookback=189,top=12": 545,
    "top=8": 363,
    "top=12": 544,
    "lookback=315,top=8": 361,
    "lookback=315": 452,
    "lookback=315,top=12": 542
   }
  }
 },
 "sensitivity": {
  "base": 0.1223,
  "lookback=189,top=8": 0.1188,
  "lookback=189": 0.1316,
  "lookback=189,top=12": 0.1425,
  "top=8": 0.1323,
  "top=12": 0.1332,
  "lookback=315,top=8": 0.0839,
  "lookback=315": 0.1247,
  "lookback=315,top=12": 0.1264
 },
 "pbo": {
  "pbo": 0.8929,
  "splits": 252,
  "median_logit": -1.3863
 },
 "halves": {
  "top100": 0.0774,
  "next100": 0.1781
 },
 "top5_symbols": [
  "DRREDDY",
  "ALKYLAMINE",
  "CDSL",
  "RAMASTEEL",
  "BHARTIARTL"
 ],
 "suspect_windows": {
  "trades_dropped": 2,
  "their_avg_r_net": -3.0625,
  "avg_r_net_if_kept": 0.1098
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
