# residual_momentum@1: validation stage

Experiment E00236, 2026-11-10. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | -0.0079 | **no** |
| costs x2.0 | avg net R > 0 | 0.049 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.0733 | yes |
| walk-forward out of sample | avg net R > 0 | 0.0372 | yes |
| positive years (base rules) | >= 3 of 5 | 3 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.6468 | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.08, 'next100': 0.1028} | yes |
| without the 5 best stocks | avg net R > 0 | 0.0435 | yes |

```json
{
 "base": {
  "trades": 506,
  "win_rate": 0.504,
  "avg_r": 0.1315,
  "avg_r_net": 0.0903,
  "sum_r_net": 45.68,
  "profit_factor": 1.277,
  "max_drawdown_r": 23.39,
  "net_inr": 43866.3,
  "costs_inr": 19620.17,
  "avg_hold_days": 26.4,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.5347
   },
   "2021": {
    "trades": 118,
    "avg_r_net": 0.0791
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.0932
   },
   "2023": {
    "trades": 107,
    "avg_r_net": 0.3044
   },
   "2024": {
    "trades": 116,
    "avg_r_net": -0.1434
   },
   "2025": {
    "trades": 47,
    "avg_r_net": 0.0137
   }
  },
  "performance": {
   "trades": 506,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 0.641,
   "sortino": 1.205,
   "recovery_factor": 1.953,
   "worst_trade_r": -2.2249,
   "tail_loss_5pct_r": -1.1487,
   "worst_month_r": -7.796,
   "round_trips_per_year": 94.8,
   "turnover_inr_per_year": 2025065.0,
   "cost_to_gross_profit": 0.0929,
   "cost_to_total_gross": 0.309,
   "exposure": 0.8456,
   "avg_open_positions": 7.116,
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
     "trades": 11,
     "sum_r_net": 5.462,
     "net_inr": 5349.92
    },
    "2020-10": {
     "trades": 9,
     "sum_r_net": 4.438,
     "net_inr": 4269.33
    },
    "2020-11": {
     "trades": 9,
     "sum_r_net": -3.205,
     "net_inr": -3111.72
    },
    "2020-12": {
     "trades": 11,
     "sum_r_net": 12.783,
     "net_inr": 11941.27
    },
    "2021-01": {
     "trades": 10,
     "sum_r_net": 5.683,
     "net_inr": 5498.12
    },
    "2021-02": {
     "trades": 7,
     "sum_r_net": -2.604,
     "net_inr": -2483.04
    },
    "2021-03": {
     "trades": 11,
     "sum_r_net": 3.162,
     "net_inr": 3173.82
    },
    "2021-04": {
     "trades": 10,
     "sum_r_net": 2.177,
     "net_inr": 2124.68
    },
    "2021-05": {
     "trades": 10,
     "sum_r_net": -0.34,
     "net_inr": -632.55
    },
    "2021-06": {
     "trades": 9,
     "sum_r_net": 3.91,
     "net_inr": 3636.39
    },
    "2021-07": {
     "trades": 9,
     "sum_r_net": 4.245,
     "net_inr": 3971.76
    },
    "2021-08": {
     "trades": 16,
     "sum_r_net": -6.578,
     "net_inr": -6405.69
    },
    "2021-09": {
     "trades": 5,
     "sum_r_net": 5.136,
     "net_inr": 4831.03
    },
    "2021-10": {
     "trades": 11,
     "sum_r_net": -0.895,
     "net_inr": -962.81
    },
    "2021-11": {
     "trades": 11,
     "sum_r_net": -1.091,
     "net_inr": -1093.87
    },
    "2021-12": {
     "trades": 9,
     "sum_r_net": -0.077,
     "net_inr": 23.4
    },
    "2022-01": {
     "trades": 12,
     "sum_r_net": 0.207,
     "net_inr": 280.33
    },
    "2022-02": {
     "trades": 10,
     "sum_r_net": 2.135,
     "net_inr": 2148.03
    },
    "2022-03": {
     "trades": 6,
     "sum_r_net": -2.457,
     "net_inr": -2069.15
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
     "trades": 2,
     "sum_r_net": -2.076,
     "net_inr": -2070.19
    },
    "2022-09": {
     "trades": 10,
     "sum_r_net": 3.359,
     "net_inr": 3383.13
    },
    "2022-10": {
     "trades": 8,
     "sum_r_net": 2.697,
     "net_inr": 2771.83
    },
    "2022-11": {
     "trades": 2,
     "sum_r_net": -2.09,
     "net_inr": -1882.91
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
     "trades": 9,
     "sum_r_net": -1.201,
     "net_inr": -1213.08
    },
    "2023-03": {
     "trades": 12,
     "sum_r_net": -1.459,
     "net_inr": -1453.77
    },
    "2023-04": {
     "trades": 6,
     "sum_r_net": 1.837,
     "net_inr": 1819.22
    },
    "2023-05": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2023-06": {
     "trades": 10,
     "sum_r_net": 11.131,
     "net_inr": 10584.09
    },
    "2023-07": {
     "trades": 9,
     "sum_r_net": 8.84,
     "net_inr": 8566.21
    },
    "2023-08": {
     "trades": 14,
     "sum_r_net": -3.423,
     "net_inr": -3019.44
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
     "sum_r_net": -3.211,
     "net_inr": -3828.24
    },
    "2024-11": {
     "trades": 7,
     "sum_r_net": -5.305,
     "net_inr": -4789.61
    },
    "2024-12": {
     "trades": 8,
     "sum_r_net": -3.021,
     "net_inr": -2686.38
    },
    "2025-01": {
     "trades": 6,
     "sum_r_net": 1.591,
     "net_inr": 1362.05
    },
    "2025-02": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2025-03": {
     "trades": 1,
     "sum_r_net": -1.166,
     "net_inr": -1144.34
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
     "trades": 12,
     "sum_r_net": -1.321,
     "net_inr": -1486.9
    },
    "2025-07": {
     "trades": 12,
     "sum_r_net": 2.897,
     "net_inr": 2753.25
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
  "mean": 0.0903,
  "lower": -0.0079,
  "upper": 0.1896,
  "p_le_0": 0.0686,
  "blocks": 56
 },
 "stress_costs": {
  "trades": 506,
  "win_rate": 0.4862,
  "avg_r": 0.1315,
  "avg_r_net": 0.049,
  "sum_r_net": 24.81,
  "profit_factor": 1.142,
  "max_drawdown_r": 28.52,
  "net_inr": 24246.13,
  "costs_inr": 39240.34,
  "avg_hold_days": 26.4,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.4952
   },
   "2021": {
    "trades": 118,
    "avg_r_net": 0.0409
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.1352
   },
   "2023": {
    "trades": 107,
    "avg_r_net": 0.2595
   },
   "2024": {
    "trades": 116,
    "avg_r_net": -0.1828
   },
   "2025": {
    "trades": 47,
    "avg_r_net": -0.0322
   }
  }
 },
 "stress_slippage": {
  "trades": 506,
  "win_rate": 0.4941,
  "avg_r": 0.1144,
  "avg_r_net": 0.0733,
  "sum_r_net": 37.1,
  "profit_factor": 1.221,
  "max_drawdown_r": 24.98,
  "net_inr": 35598.46,
  "costs_inr": 19511.63,
  "avg_hold_days": 26.4,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.5158
   },
   "2021": {
    "trades": 118,
    "avg_r_net": 0.0649
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.1086
   },
   "2023": {
    "trades": 107,
    "avg_r_net": 0.2829
   },
   "2024": {
    "trades": 116,
    "avg_r_net": -0.1583
   },
   "2025": {
    "trades": 47,
    "avg_r_net": -0.0053
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 506,
  "win_rate": 0.4862,
  "avg_r": 0.0905,
  "avg_r_net": 0.0497,
  "sum_r_net": 25.17,
  "profit_factor": 1.147,
  "max_drawdown_r": 27.94,
  "net_inr": 24753.81,
  "costs_inr": 19354.32,
  "avg_hold_days": 26.4,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.4898
   },
   "2021": {
    "trades": 118,
    "avg_r_net": 0.0451
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.1298
   },
   "2023": {
    "trades": 107,
    "avg_r_net": 0.2528
   },
   "2024": {
    "trades": 116,
    "avg_r_net": -0.1789
   },
   "2025": {
    "trades": 47,
    "avg_r_net": -0.0318
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "top=8",
   "2022": "lookback=315,top=12",
   "2023": "lookback=315,top=12",
   "2024": "lookback=189,top=12",
   "2025": "lookback=189,top=12"
  },
  "oos": {
   "trades": 504,
   "win_rate": 0.4861,
   "avg_r": 0.0793,
   "avg_r_net": 0.0372,
   "sum_r_net": 18.75,
   "profit_factor": 1.107,
   "max_drawdown_r": 25.21,
   "net_inr": 18935.08,
   "costs_inr": 19900.25,
   "avg_hold_days": 26.0,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 95,
     "avg_r_net": 0.1219
    },
    "2022": {
     "trades": 82,
     "avg_r_net": -0.0914
    },
    "2023": {
     "trades": 130,
     "avg_r_net": 0.2862
    },
    "2024": {
     "trades": 140,
     "avg_r_net": -0.1393
    },
    "2025": {
     "trades": 57,
     "avg_r_net": -0.0534
    }
   }
  },
  "base_by_year": {
   "2021": 0.0791,
   "2022": -0.0932,
   "2023": 0.3044,
   "2024": -0.1434,
   "2025": 0.0137
  }
 },
 "sensitivity": {
  "base": 0.0903,
  "lookback=189,top=8": 0.0865,
  "lookback=189": 0.0968,
  "lookback=189,top=12": 0.1185,
  "top=8": 0.093,
  "top=12": 0.1028,
  "lookback=315,top=8": 0.0507,
  "lookback=315": 0.0938,
  "lookback=315,top=12": 0.1034
 },
 "pbo": {
  "pbo": 0.6468,
  "splits": 252,
  "median_logit": -0.8473
 },
 "halves": {
  "top100": 0.08,
  "next100": 0.1028
 },
 "top5_symbols": [
  "DRREDDY",
  "CDSL",
  "RAMASTEEL",
  "HINDUNILVR",
  "KPIGREEN"
 ],
 "suspect_windows": {
  "trades_dropped": 2,
  "their_avg_r_net": -3.0625,
  "avg_r_net_if_kept": 0.0779
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
