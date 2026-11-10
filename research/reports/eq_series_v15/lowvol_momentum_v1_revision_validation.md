# lowvol_momentum@1: revision_validation stage

Experiment E00244, 2026-11-11. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0684 | yes |
| costs x2.0 | avg net R > 0 | 0.1301 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.1545 | yes |
| walk-forward out of sample | avg net R > 0 | 0.1534 | yes |
| positive years (base rules) | >= 3 of 5 | 4 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.5794 | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.1167, 'next100': 0.281} | yes |
| without the 5 best stocks | avg net R > 0 | 0.1193 | yes |

```json
{
 "base": {
  "trades": 502,
  "win_rate": 0.5259,
  "avg_r": 0.2165,
  "avg_r_net": 0.1733,
  "sum_r_net": 86.99,
  "profit_factor": 1.522,
  "max_drawdown_r": 23.81,
  "net_inr": 82152.7,
  "costs_inr": 20072.14,
  "avg_hold_days": 25.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.3309
   },
   "2021": {
    "trades": 117,
    "avg_r_net": 0.2731
   },
   "2022": {
    "trades": 65,
    "avg_r_net": -0.2713
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3713
   },
   "2024": {
    "trades": 114,
    "avg_r_net": 0.0539
   },
   "2025": {
    "trades": 47,
    "avg_r_net": 0.2015
   }
  },
  "performance": {
   "trades": 502,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 1.108,
   "sortino": 2.745,
   "recovery_factor": 3.654,
   "worst_trade_r": -1.4696,
   "tail_loss_5pct_r": -1.087,
   "worst_month_r": -6.526,
   "round_trips_per_year": 94.1,
   "turnover_inr_per_year": 2119899.0,
   "cost_to_gross_profit": 0.081,
   "cost_to_total_gross": 0.1964,
   "exposure": 0.8014,
   "avg_open_positions": 6.864,
   "max_consecutive_losses": 9,
   "positive_months": 0.4531,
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
     "sum_r_net": 4.011,
     "net_inr": 3943.2
    },
    "2020-11": {
     "trades": 8,
     "sum_r_net": -1.6,
     "net_inr": -1698.3
    },
    "2020-12": {
     "trades": 10,
     "sum_r_net": 6.946,
     "net_inr": 6494.14
    },
    "2021-01": {
     "trades": 13,
     "sum_r_net": 5.331,
     "net_inr": 5392.68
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
     "trades": 13,
     "sum_r_net": 6.38,
     "net_inr": 5628.87
    },
    "2022-10": {
     "trades": 5,
     "sum_r_net": 1.509,
     "net_inr": 1346.59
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
     "sum_r_net": -1.933,
     "net_inr": -1968.4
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
     "sum_r_net": 7.917,
     "net_inr": 6877.82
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
     "sum_r_net": 6.237,
     "net_inr": 5828.14
    },
    "2024-04": {
     "trades": 9,
     "sum_r_net": 0.06,
     "net_inr": -327.23
    },
    "2024-05": {
     "trades": 13,
     "sum_r_net": 0.614,
     "net_inr": -405.08
    },
    "2024-06": {
     "trades": 14,
     "sum_r_net": -3.349,
     "net_inr": -3409.95
    },
    "2024-07": {
     "trades": 5,
     "sum_r_net": -3.386,
     "net_inr": -2578.86
    },
    "2024-08": {
     "trades": 6,
     "sum_r_net": 4.22,
     "net_inr": 4171.77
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
     "trades": 7,
     "sum_r_net": -0.278,
     "net_inr": -516.64
    },
    "2025-07": {
     "trades": 13,
     "sum_r_net": 3.987,
     "net_inr": 3685.94
    },
    "2025-08": {
     "trades": 7,
     "sum_r_net": -1.418,
     "net_inr": -1003.75
    },
    "2025-09": {
     "trades": 10,
     "sum_r_net": 2.89,
     "net_inr": 2985.98
    },
    "2025-10": {
     "trades": 8,
     "sum_r_net": 6.373,
     "net_inr": 6382.27
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.1733,
  "lower": 0.0684,
  "upper": 0.2812,
  "p_le_0": 0.0038,
  "blocks": 58
 },
 "stress_costs": {
  "trades": 502,
  "win_rate": 0.512,
  "avg_r": 0.2165,
  "avg_r_net": 0.1301,
  "sum_r_net": 65.31,
  "profit_factor": 1.37,
  "max_drawdown_r": 28.05,
  "net_inr": 62080.56,
  "costs_inr": 40144.28,
  "avg_hold_days": 25.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.2916
   },
   "2021": {
    "trades": 117,
    "avg_r_net": 0.2327
   },
   "2022": {
    "trades": 65,
    "avg_r_net": -0.3147
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3237
   },
   "2024": {
    "trades": 114,
    "avg_r_net": 0.0133
   },
   "2025": {
    "trades": 47,
    "avg_r_net": 0.152
   }
  }
 },
 "stress_slippage": {
  "trades": 502,
  "win_rate": 0.5239,
  "avg_r": 0.1975,
  "avg_r_net": 0.1545,
  "sum_r_net": 77.58,
  "profit_factor": 1.459,
  "max_drawdown_r": 25.28,
  "net_inr": 73658.07,
  "costs_inr": 19954.98,
  "avg_hold_days": 25.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.3133
   },
   "2021": {
    "trades": 117,
    "avg_r_net": 0.2562
   },
   "2022": {
    "trades": 65,
    "avg_r_net": -0.2862
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3477
   },
   "2024": {
    "trades": 114,
    "avg_r_net": 0.037
   },
   "2025": {
    "trades": 47,
    "avg_r_net": 0.1786
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 502,
  "win_rate": 0.512,
  "avg_r": 0.171,
  "avg_r_net": 0.1284,
  "sum_r_net": 64.44,
  "profit_factor": 1.373,
  "max_drawdown_r": 27.33,
  "net_inr": 61857.08,
  "costs_inr": 19798.97,
  "avg_hold_days": 25.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.2885
   },
   "2021": {
    "trades": 117,
    "avg_r_net": 0.2325
   },
   "2022": {
    "trades": 65,
    "avg_r_net": -0.3067
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3147
   },
   "2024": {
    "trades": 114,
    "avg_r_net": 0.0135
   },
   "2025": {
    "trades": 47,
    "avg_r_net": 0.1466
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "winners_share=0.2",
   "2022": "top=8,winners_share=0.2",
   "2023": "top=8,winners_share=0.2",
   "2024": "top=8,winners_share=0.2",
   "2025": "top=12"
  },
  "oos": {
   "trades": 404,
   "win_rate": 0.5074,
   "avg_r": 0.1946,
   "avg_r_net": 0.1534,
   "sum_r_net": 61.95,
   "profit_factor": 1.432,
   "max_drawdown_r": 15.81,
   "net_inr": 61618.46,
   "costs_inr": 15417.84,
   "avg_hold_days": 25.2,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 118,
     "avg_r_net": 0.2559
    },
    "2022": {
     "trades": 52,
     "avg_r_net": -0.0883
    },
    "2023": {
     "trades": 88,
     "avg_r_net": 0.3114
    },
    "2024": {
     "trades": 89,
     "avg_r_net": -0.0365
    },
    "2025": {
     "trades": 57,
     "avg_r_net": 0.2139
    }
   }
  },
  "base_by_year": {
   "2021": 0.2731,
   "2022": -0.2713,
   "2023": 0.3713,
   "2024": 0.0539,
   "2025": 0.2015
  }
 },
 "sensitivity": {
  "base": 0.1733,
  "top=8,winners_share=0.2": 0.2016,
  "top=8": 0.1572,
  "top=8,winners_share=0.4": 0.1436,
  "winners_share=0.2": 0.1811,
  "winners_share=0.4": 0.1341,
  "top=12,winners_share=0.2": 0.1764,
  "top=12": 0.2004,
  "top=12,winners_share=0.4": 0.1142
 },
 "pbo": {
  "pbo": 0.5794,
  "splits": 252,
  "median_logit": 0.0
 },
 "halves": {
  "top100": 0.1167,
  "next100": 0.281
 },
 "top5_symbols": [
  "HAL",
  "RECLTD",
  "MINDTREE",
  "SILVERBEES",
  "TRENT"
 ],
 "suspect_windows": {
  "trades_dropped": 1,
  "their_avg_r_net": -18.0915,
  "avg_r_net_if_kept": 0.137
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
