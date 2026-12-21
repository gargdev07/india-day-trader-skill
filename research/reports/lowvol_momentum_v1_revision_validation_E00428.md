# lowvol_momentum@1: revision_validation stage

Experiment E00428, 2026-12-12. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0581 | yes |
| costs x2.0 | avg net R > 0 | 0.1188 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.1434 | yes |
| walk-forward out of sample | avg net R > 0 | 0.1718 | yes |
| positive years (base rules) | >= 3 of 5 | 4 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.4246 | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.1153, 'next100': 0.2522} | yes |
| without the 5 best stocks | avg net R > 0 | 0.1097 | yes |

```json
{
 "base": {
  "trades": 503,
  "win_rate": 0.5229,
  "avg_r": 0.2049,
  "avg_r_net": 0.1619,
  "sum_r_net": 81.41,
  "profit_factor": 1.482,
  "max_drawdown_r": 24.63,
  "net_inr": 76362.54,
  "costs_inr": 20048.44,
  "avg_hold_days": 25.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.3926
   },
   "2021": {
    "trades": 117,
    "avg_r_net": 0.2731
   },
   "2022": {
    "trades": 65,
    "avg_r_net": -0.3004
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3686
   },
   "2024": {
    "trades": 114,
    "avg_r_net": 0.0655
   },
   "2025": {
    "trades": 48,
    "avg_r_net": 0.0361
   }
  },
  "performance": {
   "trades": 503,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 1.054,
   "sortino": 2.608,
   "recovery_factor": 3.305,
   "worst_trade_r": -1.4696,
   "tail_loss_5pct_r": -1.0923,
   "worst_month_r": -6.526,
   "round_trips_per_year": 94.3,
   "turnover_inr_per_year": 2113261.0,
   "cost_to_gross_profit": 0.0821,
   "cost_to_total_gross": 0.2079,
   "exposure": 0.8014,
   "avg_open_positions": 6.857,
   "max_consecutive_losses": 9,
   "positive_months": 0.4688,
   "monthly": {
    "2020-07": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2020-08": {
     "trades": 1,
     "sum_r_net": -1.04,
     "net_inr": -1014.07
    },
    "2020-09": {
     "trades": 9,
     "sum_r_net": -0.577,
     "net_inr": -507.52
    },
    "2020-10": {
     "trades": 11,
     "sum_r_net": 5.761,
     "net_inr": 5595.25
    },
    "2020-11": {
     "trades": 8,
     "sum_r_net": -1.284,
     "net_inr": -1379.79
    },
    "2020-12": {
     "trades": 10,
     "sum_r_net": 6.946,
     "net_inr": 6494.14
    },
    "2021-01": {
     "trades": 13,
     "sum_r_net": 6.284,
     "net_inr": 6237.95
    },
    "2021-02": {
     "trades": 7,
     "sum_r_net": -2.107,
     "net_inr": -1926.25
    },
    "2021-03": {
     "trades": 12,
     "sum_r_net": -3.192,
     "net_inr": -2836.68
    },
    "2021-04": {
     "trades": 9,
     "sum_r_net": 1.973,
     "net_inr": 1799.73
    },
    "2021-05": {
     "trades": 9,
     "sum_r_net": 5.597,
     "net_inr": 5296.03
    },
    "2021-06": {
     "trades": 10,
     "sum_r_net": 1.494,
     "net_inr": 1321.08
    },
    "2021-07": {
     "trades": 10,
     "sum_r_net": 5.23,
     "net_inr": 4732.85
    },
    "2021-08": {
     "trades": 14,
     "sum_r_net": 10.405,
     "net_inr": 9941.89
    },
    "2021-09": {
     "trades": 8,
     "sum_r_net": 8.429,
     "net_inr": 8353.86
    },
    "2021-10": {
     "trades": 7,
     "sum_r_net": 4.122,
     "net_inr": 3552.46
    },
    "2021-11": {
     "trades": 11,
     "sum_r_net": -0.35,
     "net_inr": -240.21
    },
    "2021-12": {
     "trades": 7,
     "sum_r_net": -2.144,
     "net_inr": -1546.62
    },
    "2022-01": {
     "trades": 17,
     "sum_r_net": -1.686,
     "net_inr": -931.79
    },
    "2022-02": {
     "trades": 5,
     "sum_r_net": -2.942,
     "net_inr": -2759.56
    },
    "2022-03": {
     "trades": 6,
     "sum_r_net": -1.258,
     "net_inr": -1003.09
    },
    "2022-04": {
     "trades": 6,
     "sum_r_net": -6.526,
     "net_inr": -5958.49
    },
    "2022-05": {
     "trades": 3,
     "sum_r_net": -0.157,
     "net_inr": -79.39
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
     "sum_r_net": -1.047,
     "net_inr": -912.54
    },
    "2022-09": {
     "trades": 14,
     "sum_r_net": 5.332,
     "net_inr": 4587.03
    },
    "2022-10": {
     "trades": 4,
     "sum_r_net": 0.665,
     "net_inr": 512.44
    },
    "2022-11": {
     "trades": 3,
     "sum_r_net": -3.148,
     "net_inr": -2945.96
    },
    "2022-12": {
     "trades": 11,
     "sum_r_net": -2.242,
     "net_inr": -2192.85
    },
    "2023-01": {
     "trades": 9,
     "sum_r_net": -5.041,
     "net_inr": -4899.65
    },
    "2023-02": {
     "trades": 7,
     "sum_r_net": 1.795,
     "net_inr": 1785.26
    },
    "2023-03": {
     "trades": 12,
     "sum_r_net": -0.867,
     "net_inr": -916.57
    },
    "2023-04": {
     "trades": 7,
     "sum_r_net": 1.301,
     "net_inr": 1276.93
    },
    "2023-05": {
     "trades": 3,
     "sum_r_net": -3.169,
     "net_inr": -3089.72
    },
    "2023-06": {
     "trades": 7,
     "sum_r_net": 8.569,
     "net_inr": 8272.18
    },
    "2023-07": {
     "trades": 11,
     "sum_r_net": 11.993,
     "net_inr": 11653.78
    },
    "2023-08": {
     "trades": 11,
     "sum_r_net": 6.553,
     "net_inr": 5615.06
    },
    "2023-09": {
     "trades": 9,
     "sum_r_net": 2.503,
     "net_inr": 2398.3
    },
    "2023-10": {
     "trades": 13,
     "sum_r_net": -1.709,
     "net_inr": -1689.78
    },
    "2023-11": {
     "trades": 7,
     "sum_r_net": -2.014,
     "net_inr": -1954.21
    },
    "2023-12": {
     "trades": 10,
     "sum_r_net": 7.231,
     "net_inr": 6880.67
    },
    "2024-01": {
     "trades": 11,
     "sum_r_net": 10.428,
     "net_inr": 10063.99
    },
    "2024-02": {
     "trades": 8,
     "sum_r_net": 9.786,
     "net_inr": 9159.52
    },
    "2024-03": {
     "trades": 13,
     "sum_r_net": 6.547,
     "net_inr": 6135.84
    },
    "2024-04": {
     "trades": 9,
     "sum_r_net": 0.06,
     "net_inr": -327.23
    },
    "2024-05": {
     "trades": 13,
     "sum_r_net": 0.598,
     "net_inr": -426.06
    },
    "2024-06": {
     "trades": 14,
     "sum_r_net": -3.349,
     "net_inr": -3409.95
    },
    "2024-07": {
     "trades": 4,
     "sum_r_net": -2.338,
     "net_inr": -1535.93
    },
    "2024-08": {
     "trades": 7,
     "sum_r_net": 4.206,
     "net_inr": 4157.69
    },
    "2024-09": {
     "trades": 11,
     "sum_r_net": -0.954,
     "net_inr": -1618.53
    },
    "2024-10": {
     "trades": 12,
     "sum_r_net": -0.946,
     "net_inr": -1344.41
    },
    "2024-11": {
     "trades": 6,
     "sum_r_net": -4.0,
     "net_inr": -3681.02
    },
    "2024-12": {
     "trades": 7,
     "sum_r_net": 0.46,
     "net_inr": 577.65
    },
    "2025-01": {
     "trades": 8,
     "sum_r_net": -0.498,
     "net_inr": -608.0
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
     "trades": 2,
     "sum_r_net": -2.084,
     "net_inr": -2002.33
    },
    "2025-06": {
     "trades": 9,
     "sum_r_net": -2.522,
     "net_inr": -2695.33
    },
    "2025-07": {
     "trades": 12,
     "sum_r_net": 4.397,
     "net_inr": 4094.65
    },
    "2025-08": {
     "trades": 8,
     "sum_r_net": 0.102,
     "net_inr": 370.53
    },
    "2025-09": {
     "trades": 9,
     "sum_r_net": 0.069,
     "net_inr": 183.11
    },
    "2025-10": {
     "trades": 8,
     "sum_r_net": 1.771,
     "net_inr": 1746.2
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.1619,
  "lower": 0.0581,
  "upper": 0.2667,
  "p_le_0": 0.0056,
  "blocks": 58
 },
 "stress_costs": {
  "trades": 503,
  "win_rate": 0.5089,
  "avg_r": 0.2049,
  "avg_r_net": 0.1188,
  "sum_r_net": 59.74,
  "profit_factor": 1.334,
  "max_drawdown_r": 28.87,
  "net_inr": 56314.1,
  "costs_inr": 40096.88,
  "avg_hold_days": 25.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.3532
   },
   "2021": {
    "trades": 117,
    "avg_r_net": 0.2327
   },
   "2022": {
    "trades": 65,
    "avg_r_net": -0.3436
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3211
   },
   "2024": {
    "trades": 114,
    "avg_r_net": 0.0248
   },
   "2025": {
    "trades": 48,
    "avg_r_net": -0.0125
   }
  }
 },
 "stress_slippage": {
  "trades": 503,
  "win_rate": 0.5209,
  "avg_r": 0.1862,
  "avg_r_net": 0.1434,
  "sum_r_net": 72.13,
  "profit_factor": 1.421,
  "max_drawdown_r": 26.09,
  "net_inr": 67982.97,
  "costs_inr": 19933.97,
  "avg_hold_days": 25.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.3744
   },
   "2021": {
    "trades": 117,
    "avg_r_net": 0.2562
   },
   "2022": {
    "trades": 65,
    "avg_r_net": -0.3148
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3452
   },
   "2024": {
    "trades": 114,
    "avg_r_net": 0.0485
   },
   "2025": {
    "trades": 48,
    "avg_r_net": 0.016
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 503,
  "win_rate": 0.5089,
  "avg_r": 0.1601,
  "avg_r_net": 0.1176,
  "sum_r_net": 59.17,
  "profit_factor": 1.338,
  "max_drawdown_r": 28.1,
  "net_inr": 56475.8,
  "costs_inr": 19780.62,
  "avg_hold_days": 25.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.349
   },
   "2021": {
    "trades": 117,
    "avg_r_net": 0.2325
   },
   "2022": {
    "trades": 65,
    "avg_r_net": -0.3346
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3124
   },
   "2024": {
    "trades": 114,
    "avg_r_net": 0.0249
   },
   "2025": {
    "trades": 48,
    "avg_r_net": -0.0121
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "top=12,winners_share=0.2",
   "2022": "top=8,winners_share=0.2",
   "2023": "top=8,winners_share=0.2",
   "2024": "top=8,winners_share=0.2",
   "2025": "top=8,winners_share=0.2"
  },
  "oos": {
   "trades": 410,
   "win_rate": 0.5171,
   "avg_r": 0.2121,
   "avg_r_net": 0.1718,
   "sum_r_net": 70.44,
   "profit_factor": 1.484,
   "max_drawdown_r": 15.52,
   "net_inr": 69045.14,
   "costs_inr": 15299.16,
   "avg_hold_days": 25.3,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 142,
     "avg_r_net": 0.2754
    },
    "2022": {
     "trades": 53,
     "avg_r_net": -0.1168
    },
    "2023": {
     "trades": 88,
     "avg_r_net": 0.344
    },
    "2024": {
     "trades": 89,
     "avg_r_net": -0.042
    },
    "2025": {
     "trades": 38,
     "avg_r_net": 0.2891
    }
   }
  },
  "base_by_year": {
   "2021": 0.2731,
   "2022": -0.3004,
   "2023": 0.3686,
   "2024": 0.0655,
   "2025": 0.0361
  },
  "eligible_training_trades": {
   "2021": {
    "base": 39,
    "top=8,winners_share=0.2": 31,
    "top=8": 31,
    "top=8,winners_share=0.4": 31,
    "winners_share=0.2": 39,
    "winners_share=0.4": 39,
    "top=12,winners_share=0.2": 47,
    "top=12": 47,
    "top=12,winners_share=0.4": 47
   },
   "2022": {
    "base": 156,
    "top=8,winners_share=0.2": 125,
    "top=8": 124,
    "top=8,winners_share=0.4": 127,
    "winners_share=0.2": 157,
    "winners_share=0.4": 157,
    "top=12,winners_share=0.2": 189,
    "top=12": 187,
    "top=12,winners_share=0.4": 189
   },
   "2023": {
    "base": 226,
    "top=8,winners_share=0.2": 183,
    "top=8": 179,
    "top=8,winners_share=0.4": 179,
    "winners_share=0.2": 230,
    "winners_share=0.4": 224,
    "top=12,winners_share=0.2": 277,
    "top=12": 273,
    "top=12,winners_share=0.4": 270
   },
   "2024": {
    "base": 332,
    "top=8,winners_share=0.2": 267,
    "top=8": 265,
    "top=8,winners_share=0.4": 261,
    "winners_share=0.2": 335,
    "winners_share=0.4": 328,
    "top=12,winners_share=0.2": 403,
    "top=12": 399,
    "top=12,winners_share=0.4": 396
   },
   "2025": {
    "base": 447,
    "top=8,winners_share=0.2": 356,
    "top=8": 357,
    "top=8,winners_share=0.4": 356,
    "winners_share=0.2": 447,
    "winners_share=0.4": 445,
    "top=12,winners_share=0.2": 538,
    "top=12": 537,
    "top=12,winners_share=0.4": 535
   }
  }
 },
 "sensitivity": {
  "base": 0.1619,
  "top=8,winners_share=0.2": 0.2103,
  "top=8": 0.1532,
  "top=8,winners_share=0.4": 0.0914,
  "winners_share=0.2": 0.1878,
  "winners_share=0.4": 0.1204,
  "top=12,winners_share=0.2": 0.1881,
  "top=12": 0.1859,
  "top=12,winners_share=0.4": 0.0936
 },
 "pbo": {
  "pbo": 0.4246,
  "splits": 252,
  "median_logit": 0.4055
 },
 "halves": {
  "top100": 0.1153,
  "next100": 0.2522
 },
 "top5_symbols": [
  "HAL",
  "RECLTD",
  "MINDTREE",
  "TRENT",
  "AUROPHARMA"
 ],
 "suspect_windows": {
  "trades_dropped": 0,
  "their_avg_r_net": null,
  "avg_r_net_if_kept": 0.1619
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
