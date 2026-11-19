# mom2_plain@1: validation stage

Experiment E00342, 2026-11-19. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.7214 | yes |
| costs x2.0 | avg net R > 0 | 1.2494 | yes |
| slippage 10.0 bps | avg net R > 0 | 1.2735 | yes |
| walk-forward out of sample | avg net R > 0 | 0.8145 | yes |
| positive years (base rules) | >= 3 of 5 | 5 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | reported only (protocol v22) | 0.7183 | yes |
| both universe halves | avg net R > 0 | {'top100': 0.9349, 'next100': 1.4851} | yes |
| without the 5 best stocks | avg net R > 0 | 0.867 | yes |

```json
{
 "base": {
  "trades": 326,
  "win_rate": 0.5552,
  "avg_r": 1.3292,
  "avg_r_net": 1.2894,
  "sum_r_net": 420.33,
  "profit_factor": 3.332,
  "max_drawdown_r": 39.52,
  "net_inr": 408979.38,
  "costs_inr": 12370.56,
  "avg_hold_days": 84.4,
  "data_ended": 14,
  "by_year": {
   "2020": {
    "trades": 35,
    "avg_r_net": 3.4208
   },
   "2021": {
    "trades": 62,
    "avg_r_net": 1.6132
   },
   "2022": {
    "trades": 68,
    "avg_r_net": 0.3097
   },
   "2023": {
    "trades": 59,
    "avg_r_net": 2.323
   },
   "2024": {
    "trades": 45,
    "avg_r_net": 0.4119
   },
   "2025": {
    "trades": 57,
    "avg_r_net": 0.4199
   }
  },
  "performance": {
   "trades": 326,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 1.581,
   "sortino": 5.62,
   "recovery_factor": 10.635,
   "worst_trade_r": -7.3302,
   "tail_loss_5pct_r": -3.8902,
   "worst_month_r": -25.201,
   "round_trips_per_year": 61.1,
   "turnover_inr_per_year": 1243308.0,
   "cost_to_gross_profit": 0.0211,
   "cost_to_total_gross": 0.0294,
   "exposure": 0.9995,
   "avg_open_positions": 14.29,
   "max_consecutive_losses": 8,
   "positive_months": 0.6719,
   "monthly": {
    "2020-07": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2020-08": {
     "trades": 5,
     "sum_r_net": 3.905,
     "net_inr": 3836.39
    },
    "2020-09": {
     "trades": 5,
     "sum_r_net": 2.139,
     "net_inr": 1916.62
    },
    "2020-10": {
     "trades": 4,
     "sum_r_net": 0.618,
     "net_inr": 612.27
    },
    "2020-11": {
     "trades": 2,
     "sum_r_net": -0.195,
     "net_inr": -190.26
    },
    "2020-12": {
     "trades": 4,
     "sum_r_net": 5.401,
     "net_inr": 5368.57
    },
    "2021-01": {
     "trades": 5,
     "sum_r_net": -0.546,
     "net_inr": -450.17
    },
    "2021-02": {
     "trades": 4,
     "sum_r_net": -1.292,
     "net_inr": -1229.14
    },
    "2021-03": {
     "trades": 5,
     "sum_r_net": 41.45,
     "net_inr": 40424.32
    },
    "2021-04": {
     "trades": 5,
     "sum_r_net": 7.414,
     "net_inr": 6782.18
    },
    "2021-05": {
     "trades": 5,
     "sum_r_net": 17.919,
     "net_inr": 17383.61
    },
    "2021-06": {
     "trades": 5,
     "sum_r_net": 1.271,
     "net_inr": 1160.9
    },
    "2021-07": {
     "trades": 7,
     "sum_r_net": 54.69,
     "net_inr": 54108.75
    },
    "2021-08": {
     "trades": 3,
     "sum_r_net": 26.923,
     "net_inr": 25799.22
    },
    "2021-09": {
     "trades": 4,
     "sum_r_net": -0.429,
     "net_inr": -395.91
    },
    "2021-10": {
     "trades": 8,
     "sum_r_net": -1.626,
     "net_inr": -1893.88
    },
    "2021-11": {
     "trades": 5,
     "sum_r_net": 12.473,
     "net_inr": 12389.44
    },
    "2021-12": {
     "trades": 6,
     "sum_r_net": -8.018,
     "net_inr": -7925.49
    },
    "2022-01": {
     "trades": 6,
     "sum_r_net": 0.221,
     "net_inr": 222.38
    },
    "2022-02": {
     "trades": 6,
     "sum_r_net": 16.696,
     "net_inr": 13487.65
    },
    "2022-03": {
     "trades": 6,
     "sum_r_net": 4.356,
     "net_inr": 4006.33
    },
    "2022-04": {
     "trades": 5,
     "sum_r_net": 0.048,
     "net_inr": -580.25
    },
    "2022-05": {
     "trades": 4,
     "sum_r_net": 0.475,
     "net_inr": 398.43
    },
    "2022-06": {
     "trades": 5,
     "sum_r_net": -1.215,
     "net_inr": -1902.14
    },
    "2022-07": {
     "trades": 6,
     "sum_r_net": -5.244,
     "net_inr": -5193.01
    },
    "2022-08": {
     "trades": 7,
     "sum_r_net": -1.711,
     "net_inr": -1772.54
    },
    "2022-09": {
     "trades": 5,
     "sum_r_net": 4.258,
     "net_inr": 4112.22
    },
    "2022-10": {
     "trades": 8,
     "sum_r_net": -5.213,
     "net_inr": -5117.01
    },
    "2022-11": {
     "trades": 6,
     "sum_r_net": 1.642,
     "net_inr": 1590.63
    },
    "2022-12": {
     "trades": 5,
     "sum_r_net": -0.787,
     "net_inr": -749.22
    },
    "2023-01": {
     "trades": 4,
     "sum_r_net": -1.771,
     "net_inr": -1754.41
    },
    "2023-02": {
     "trades": 4,
     "sum_r_net": 42.543,
     "net_inr": 42515.09
    },
    "2023-03": {
     "trades": 6,
     "sum_r_net": -13.579,
     "net_inr": -13294.15
    },
    "2023-04": {
     "trades": 6,
     "sum_r_net": -3.657,
     "net_inr": -3458.89
    },
    "2023-05": {
     "trades": 4,
     "sum_r_net": 1.777,
     "net_inr": 1710.04
    },
    "2023-06": {
     "trades": 5,
     "sum_r_net": 7.959,
     "net_inr": 7162.05
    },
    "2023-07": {
     "trades": 3,
     "sum_r_net": 1.265,
     "net_inr": 1299.81
    },
    "2023-08": {
     "trades": 5,
     "sum_r_net": 17.548,
     "net_inr": 17342.12
    },
    "2023-09": {
     "trades": 7,
     "sum_r_net": 7.106,
     "net_inr": 7034.1
    },
    "2023-10": {
     "trades": 7,
     "sum_r_net": 5.959,
     "net_inr": 5858.2
    },
    "2023-11": {
     "trades": 4,
     "sum_r_net": -2.829,
     "net_inr": -2765.2
    },
    "2023-12": {
     "trades": 4,
     "sum_r_net": 7.297,
     "net_inr": 7215.25
    },
    "2024-01": {
     "trades": 3,
     "sum_r_net": 3.67,
     "net_inr": 3358.61
    },
    "2024-02": {
     "trades": 5,
     "sum_r_net": 56.804,
     "net_inr": 56394.51
    },
    "2024-03": {
     "trades": 5,
     "sum_r_net": 29.566,
     "net_inr": 29284.87
    },
    "2024-04": {
     "trades": 2,
     "sum_r_net": 2.939,
     "net_inr": 2824.26
    },
    "2024-05": {
     "trades": 3,
     "sum_r_net": 8.652,
     "net_inr": 8624.7
    },
    "2024-06": {
     "trades": 3,
     "sum_r_net": 25.017,
     "net_inr": 24936.69
    },
    "2024-07": {
     "trades": 4,
     "sum_r_net": -0.359,
     "net_inr": -474.45
    },
    "2024-08": {
     "trades": 5,
     "sum_r_net": 17.321,
     "net_inr": 17228.41
    },
    "2024-09": {
     "trades": 2,
     "sum_r_net": 0.732,
     "net_inr": 192.86
    },
    "2024-10": {
     "trades": 6,
     "sum_r_net": 21.069,
     "net_inr": 20634.32
    },
    "2024-11": {
     "trades": 5,
     "sum_r_net": 5.152,
     "net_inr": 5273.53
    },
    "2024-12": {
     "trades": 3,
     "sum_r_net": -2.583,
     "net_inr": -2462.96
    },
    "2025-01": {
     "trades": 6,
     "sum_r_net": -6.155,
     "net_inr": -5801.67
    },
    "2025-02": {
     "trades": 7,
     "sum_r_net": -5.584,
     "net_inr": -5176.53
    },
    "2025-03": {
     "trades": 10,
     "sum_r_net": -25.201,
     "net_inr": -21216.06
    },
    "2025-04": {
     "trades": 7,
     "sum_r_net": 4.601,
     "net_inr": 3225.01
    },
    "2025-05": {
     "trades": 6,
     "sum_r_net": 3.261,
     "net_inr": 2640.92
    },
    "2025-06": {
     "trades": 4,
     "sum_r_net": 16.309,
     "net_inr": 15462.81
    },
    "2025-07": {
     "trades": 5,
     "sum_r_net": 3.684,
     "net_inr": 3075.49
    },
    "2025-08": {
     "trades": 4,
     "sum_r_net": 0.479,
     "net_inr": 218.54
    },
    "2025-09": {
     "trades": 4,
     "sum_r_net": 2.166,
     "net_inr": 2291.85
    },
    "2025-10": {
     "trades": 17,
     "sum_r_net": 13.55,
     "net_inr": 13378.77
    }
   }
  }
 },
 "bootstrap": {
  "mean": 1.2894,
  "lower": 0.7214,
  "upper": 1.9036,
  "p_le_0": 0.0,
  "blocks": 63
 },
 "stress_costs": {
  "trades": 326,
  "win_rate": 0.5337,
  "avg_r": 1.3292,
  "avg_r_net": 1.2494,
  "sum_r_net": 407.31,
  "profit_factor": 3.193,
  "max_drawdown_r": 40.5,
  "net_inr": 396608.82,
  "costs_inr": 24741.12,
  "avg_hold_days": 84.4,
  "data_ended": 14,
  "by_year": {
   "2020": {
    "trades": 35,
    "avg_r_net": 3.3789
   },
   "2021": {
    "trades": 62,
    "avg_r_net": 1.573
   },
   "2022": {
    "trades": 68,
    "avg_r_net": 0.271
   },
   "2023": {
    "trades": 59,
    "avg_r_net": 2.2825
   },
   "2024": {
    "trades": 45,
    "avg_r_net": 0.3728
   },
   "2025": {
    "trades": 57,
    "avg_r_net": 0.3798
   }
  }
 },
 "stress_slippage": {
  "trades": 326,
  "win_rate": 0.5491,
  "avg_r": 1.3134,
  "avg_r_net": 1.2735,
  "sum_r_net": 415.15,
  "profit_factor": 3.281,
  "max_drawdown_r": 39.83,
  "net_inr": 404155.84,
  "costs_inr": 12367.74,
  "avg_hold_days": 84.4,
  "data_ended": 14,
  "by_year": {
   "2020": {
    "trades": 35,
    "avg_r_net": 3.402
   },
   "2021": {
    "trades": 62,
    "avg_r_net": 1.5967
   },
   "2022": {
    "trades": 68,
    "avg_r_net": 0.2952
   },
   "2023": {
    "trades": 59,
    "avg_r_net": 2.3059
   },
   "2024": {
    "trades": 45,
    "avg_r_net": 0.3971
   },
   "2025": {
    "trades": 57,
    "avg_r_net": 0.4053
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 326,
  "win_rate": 0.5399,
  "avg_r": 1.2908,
  "avg_r_net": 1.2509,
  "sum_r_net": 407.79,
  "profit_factor": 3.208,
  "max_drawdown_r": 40.28,
  "net_inr": 396733.56,
  "costs_inr": 12361.12,
  "avg_hold_days": 84.4,
  "data_ended": 14,
  "by_year": {
   "2020": {
    "trades": 35,
    "avg_r_net": 3.3752
   },
   "2021": {
    "trades": 62,
    "avg_r_net": 1.5731
   },
   "2022": {
    "trades": 68,
    "avg_r_net": 0.2747
   },
   "2023": {
    "trades": 59,
    "avg_r_net": 2.2813
   },
   "2024": {
    "trades": 45,
    "avg_r_net": 0.3764
   },
   "2025": {
    "trades": 57,
    "avg_r_net": 0.3844
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "top=20",
   "2022": "top=20",
   "2023": "top=10",
   "2024": "top=20",
   "2025": "top=10"
  },
  "oos": {
   "trades": 294,
   "win_rate": 0.5034,
   "avg_r": 0.8538,
   "avg_r_net": 0.8145,
   "sum_r_net": 239.47,
   "profit_factor": 2.258,
   "max_drawdown_r": 30.57,
   "net_inr": 234858.91,
   "costs_inr": 11026.02,
   "avg_hold_days": 87.7,
   "data_ended": 9,
   "by_year": {
    "2021": {
     "trades": 70,
     "avg_r_net": 1.8263
    },
    "2022": {
     "trades": 71,
     "avg_r_net": 0.2273
    },
    "2023": {
     "trades": 50,
     "avg_r_net": 1.3902
    },
    "2024": {
     "trades": 63,
     "avg_r_net": 0.4137
    },
    "2025": {
     "trades": 40,
     "avg_r_net": -0.0019
    }
   }
  },
  "base_by_year": {
   "2021": 1.6132,
   "2022": 0.3097,
   "2023": 2.323,
   "2024": 0.4119,
   "2025": 0.4199
  }
 },
 "sensitivity": {
  "base": 1.2894,
  "top=10": 1.2281,
  "top=10,weighting=inverse_vol": 1.2281,
  "weighting=inverse_vol": 1.2894,
  "top=20": 1.2759,
  "top=20,weighting=inverse_vol": 1.2759,
  "regime_filter=True,top=10": 1.0359,
  "regime_filter=True,top=10,weighting=inverse_vol": 1.0359,
  "regime_filter=True": 1.0701,
  "regime_filter=True,weighting=inverse_vol": 1.0701,
  "regime_filter=True,top=20": 1.0602,
  "regime_filter=True,top=20,weighting=inverse_vol": 1.0602
 },
 "pbo": {
  "pbo": 0.7183,
  "splits": 252,
  "median_logit": -0.9985,
  "single": 0.7302,
  "distribution": {
   "median": 0.7183,
   "share_le_030": 0.009,
   "min": 0.25,
   "max": 0.9762,
   "n": 117
  },
  "rule": "median over the evaluation set"
 },
 "halves": {
  "top100": 0.9349,
  "next100": 1.4851
 },
 "top5_symbols": [
  "RVNL",
  "RAMASTEEL",
  "IRCON",
  "DIXON",
  "MAZDOCK"
 ],
 "suspect_windows": {
  "trades_dropped": 3,
  "their_avg_r_net": -0.2245,
  "avg_r_net_if_kept": 1.2756
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 12 variants were run for this strategy (the trials PBO accounts for).
