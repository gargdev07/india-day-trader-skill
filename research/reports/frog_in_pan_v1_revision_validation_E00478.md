# frog_in_pan@1: revision_validation stage

Experiment E00478, 2026-12-13. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0061 | yes |
| costs x2.0 | avg net R > 0 | 0.0797 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.1034 | yes |
| walk-forward out of sample | avg net R > 0 | 0.0311 | yes |
| positive years (base rules) | >= 3 of 5 | 3 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.4841 | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.0358, 'next100': 0.2604} | yes |
| without the 5 best stocks | avg net R > 0 | 0.0442 | yes |

```json
{
 "base": {
  "trades": 504,
  "win_rate": 0.4821,
  "avg_r": 0.1578,
  "avg_r_net": 0.1187,
  "sum_r_net": 59.84,
  "profit_factor": 1.316,
  "max_drawdown_r": 30.78,
  "net_inr": 58877.87,
  "costs_inr": 18376.78,
  "avg_hold_days": 24.9,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.6693
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.2537
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.3136
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3228
   },
   "2024": {
    "trades": 110,
    "avg_r_net": -0.1906
   },
   "2025": {
    "trades": 46,
    "avg_r_net": 0.0713
   }
  },
  "performance": {
   "trades": 504,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 0.737,
   "sortino": 1.609,
   "recovery_factor": 1.944,
   "worst_trade_r": -1.3766,
   "tail_loss_5pct_r": -1.0758,
   "worst_month_r": -8.447,
   "round_trips_per_year": 94.5,
   "turnover_inr_per_year": 1824300.0,
   "cost_to_gross_profit": 0.075,
   "cost_to_total_gross": 0.2379,
   "exposure": 0.8014,
   "avg_open_positions": 6.687,
   "max_consecutive_losses": 12,
   "positive_months": 0.375,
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
     "sum_r_net": 7.794,
     "net_inr": 7623.8
    },
    "2020-10": {
     "trades": 10,
     "sum_r_net": 8.623,
     "net_inr": 8413.29
    },
    "2020-11": {
     "trades": 10,
     "sum_r_net": -1.177,
     "net_inr": -1203.69
    },
    "2020-12": {
     "trades": 11,
     "sum_r_net": 7.047,
     "net_inr": 6557.27
    },
    "2021-01": {
     "trades": 10,
     "sum_r_net": 9.086,
     "net_inr": 8639.4
    },
    "2021-02": {
     "trades": 8,
     "sum_r_net": 5.893,
     "net_inr": 5545.57
    },
    "2021-03": {
     "trades": 14,
     "sum_r_net": 3.046,
     "net_inr": 3188.15
    },
    "2021-04": {
     "trades": 7,
     "sum_r_net": -1.644,
     "net_inr": -1664.84
    },
    "2021-05": {
     "trades": 10,
     "sum_r_net": 7.906,
     "net_inr": 7533.25
    },
    "2021-06": {
     "trades": 10,
     "sum_r_net": 5.502,
     "net_inr": 5476.57
    },
    "2021-07": {
     "trades": 12,
     "sum_r_net": 6.112,
     "net_inr": 5813.25
    },
    "2021-08": {
     "trades": 14,
     "sum_r_net": -0.988,
     "net_inr": -857.65
    },
    "2021-09": {
     "trades": 6,
     "sum_r_net": -1.573,
     "net_inr": -1130.86
    },
    "2021-10": {
     "trades": 7,
     "sum_r_net": 1.349,
     "net_inr": 1217.16
    },
    "2021-11": {
     "trades": 11,
     "sum_r_net": 3.555,
     "net_inr": 3462.91
    },
    "2021-12": {
     "trades": 9,
     "sum_r_net": 0.095,
     "net_inr": -59.71
    },
    "2022-01": {
     "trades": 14,
     "sum_r_net": -2.177,
     "net_inr": -2298.94
    },
    "2022-02": {
     "trades": 9,
     "sum_r_net": -2.895,
     "net_inr": -2618.39
    },
    "2022-03": {
     "trades": 6,
     "sum_r_net": -0.385,
     "net_inr": -131.51
    },
    "2022-04": {
     "trades": 8,
     "sum_r_net": -8.447,
     "net_inr": -7857.71
    },
    "2022-05": {
     "trades": 2,
     "sum_r_net": -0.079,
     "net_inr": -54.79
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
     "net_inr": -768.13
    },
    "2022-09": {
     "trades": 14,
     "sum_r_net": 3.051,
     "net_inr": 2127.74
    },
    "2022-10": {
     "trades": 4,
     "sum_r_net": -0.253,
     "net_inr": -282.11
    },
    "2022-11": {
     "trades": 4,
     "sum_r_net": -4.209,
     "net_inr": -3902.93
    },
    "2022-12": {
     "trades": 10,
     "sum_r_net": -1.745,
     "net_inr": -1343.81
    },
    "2023-01": {
     "trades": 10,
     "sum_r_net": -4.646,
     "net_inr": -4175.56
    },
    "2023-02": {
     "trades": 9,
     "sum_r_net": -1.019,
     "net_inr": -933.04
    },
    "2023-03": {
     "trades": 10,
     "sum_r_net": -0.026,
     "net_inr": -70.03
    },
    "2023-04": {
     "trades": 7,
     "sum_r_net": 0.776,
     "net_inr": 754.45
    },
    "2023-05": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2023-06": {
     "trades": 11,
     "sum_r_net": 17.279,
     "net_inr": 16759.36
    },
    "2023-07": {
     "trades": 10,
     "sum_r_net": 9.021,
     "net_inr": 8724.55
    },
    "2023-08": {
     "trades": 12,
     "sum_r_net": 3.413,
     "net_inr": 3272.81
    },
    "2023-09": {
     "trades": 8,
     "sum_r_net": 1.132,
     "net_inr": 1462.94
    },
    "2023-10": {
     "trades": 14,
     "sum_r_net": -2.486,
     "net_inr": -2432.01
    },
    "2023-11": {
     "trades": 5,
     "sum_r_net": -0.067,
     "net_inr": -68.51
    },
    "2023-12": {
     "trades": 12,
     "sum_r_net": 8.783,
     "net_inr": 8545.0
    },
    "2024-01": {
     "trades": 11,
     "sum_r_net": -0.216,
     "net_inr": -112.33
    },
    "2024-02": {
     "trades": 11,
     "sum_r_net": 4.575,
     "net_inr": 4450.46
    },
    "2024-03": {
     "trades": 11,
     "sum_r_net": 0.787,
     "net_inr": 688.51
    },
    "2024-04": {
     "trades": 7,
     "sum_r_net": -1.51,
     "net_inr": -1497.19
    },
    "2024-05": {
     "trades": 15,
     "sum_r_net": -3.312,
     "net_inr": -3501.4
    },
    "2024-06": {
     "trades": 11,
     "sum_r_net": -6.952,
     "net_inr": -6778.67
    },
    "2024-07": {
     "trades": 4,
     "sum_r_net": -3.491,
     "net_inr": -2498.68
    },
    "2024-08": {
     "trades": 7,
     "sum_r_net": 3.485,
     "net_inr": 3580.84
    },
    "2024-09": {
     "trades": 11,
     "sum_r_net": -2.118,
     "net_inr": -2758.9
    },
    "2024-10": {
     "trades": 12,
     "sum_r_net": -4.653,
     "net_inr": -5021.46
    },
    "2024-11": {
     "trades": 3,
     "sum_r_net": -2.827,
     "net_inr": -2603.9
    },
    "2024-12": {
     "trades": 8,
     "sum_r_net": -1.429,
     "net_inr": -1213.64
    },
    "2025-01": {
     "trades": 7,
     "sum_r_net": -0.388,
     "net_inr": -504.18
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
     "trades": 1,
     "sum_r_net": -1.045,
     "net_inr": -988.86
    },
    "2025-06": {
     "trades": 9,
     "sum_r_net": -1.35,
     "net_inr": -1522.23
    },
    "2025-07": {
     "trades": 16,
     "sum_r_net": 6.322,
     "net_inr": 6151.63
    },
    "2025-08": {
     "trades": 5,
     "sum_r_net": -0.397,
     "net_inr": -45.3
    },
    "2025-09": {
     "trades": 8,
     "sum_r_net": 1.547,
     "net_inr": 1546.09
    },
    "2025-10": {
     "trades": 7,
     "sum_r_net": -1.798,
     "net_inr": -1756.17
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.1187,
  "lower": 0.0061,
  "upper": 0.2294,
  "p_le_0": 0.0412,
  "blocks": 56
 },
 "stress_costs": {
  "trades": 504,
  "win_rate": 0.4663,
  "avg_r": 0.1578,
  "avg_r_net": 0.0797,
  "sum_r_net": 40.15,
  "profit_factor": 1.201,
  "max_drawdown_r": 34.49,
  "net_inr": 40501.09,
  "costs_inr": 36753.56,
  "avg_hold_days": 24.9,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.6349
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.2176
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.3542
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.2793
   },
   "2024": {
    "trades": 110,
    "avg_r_net": -0.2279
   },
   "2025": {
    "trades": 46,
    "avg_r_net": 0.0282
   }
  }
 },
 "stress_slippage": {
  "trades": 504,
  "win_rate": 0.4762,
  "avg_r": 0.1422,
  "avg_r_net": 0.1034,
  "sum_r_net": 52.13,
  "profit_factor": 1.272,
  "max_drawdown_r": 31.96,
  "net_inr": 52452.49,
  "costs_inr": 18323.16,
  "avg_hold_days": 24.9,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.6542
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.2399
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.3261
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3026
   },
   "2024": {
    "trades": 110,
    "avg_r_net": -0.2036
   },
   "2025": {
    "trades": 46,
    "avg_r_net": 0.054
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 504,
  "win_rate": 0.4722,
  "avg_r": 0.1203,
  "avg_r_net": 0.0819,
  "sum_r_net": 41.25,
  "profit_factor": 1.211,
  "max_drawdown_r": 33.6,
  "net_inr": 41939.99,
  "costs_inr": 18199.43,
  "avg_hold_days": 24.9,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.6328
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.2202
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.3438
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.2742
   },
   "2024": {
    "trades": 110,
    "avg_r_net": -0.2217
   },
   "2025": {
    "trades": 46,
    "avg_r_net": 0.0295
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "winners_share=0.2",
   "2022": "top=8",
   "2023": "top=8",
   "2024": "base",
   "2025": "base"
  },
  "oos": {
   "trades": 418,
   "win_rate": 0.4545,
   "avg_r": 0.0705,
   "avg_r_net": 0.0311,
   "sum_r_net": 13.0,
   "profit_factor": 1.077,
   "max_drawdown_r": 32.9,
   "net_inr": 13358.39,
   "costs_inr": 15331.81,
   "avg_hold_days": 24.4,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 119,
     "avg_r_net": 0.2023
    },
    "2022": {
     "trades": 55,
     "avg_r_net": -0.349
    },
    "2023": {
     "trades": 88,
     "avg_r_net": 0.2931
    },
    "2024": {
     "trades": 110,
     "avg_r_net": -0.1906
    },
    "2025": {
     "trades": 46,
     "avg_r_net": 0.0713
    }
   }
  },
  "base_by_year": {
   "2021": 0.2537,
   "2022": -0.3136,
   "2023": 0.3228,
   "2024": -0.1906,
   "2025": 0.0713
  },
  "eligible_training_trades": {
   "2021": {
    "base": 42,
    "top=8,winners_share=0.2": 34,
    "top=8": 34,
    "top=8,winners_share=0.4": 34,
    "winners_share=0.2": 41,
    "winners_share=0.4": 42,
    "top=12,winners_share=0.2": 50,
    "top=12": 50,
    "top=12,winners_share=0.4": 50
   },
   "2022": {
    "base": 160,
    "top=8,winners_share=0.2": 127,
    "top=8": 127,
    "top=8,winners_share=0.4": 127,
    "winners_share=0.2": 158,
    "winners_share=0.4": 159,
    "top=12,winners_share=0.2": 190,
    "top=12": 191,
    "top=12,winners_share=0.4": 191
   },
   "2023": {
    "base": 232,
    "top=8,winners_share=0.2": 186,
    "top=8": 184,
    "top=8,winners_share=0.4": 185,
    "winners_share=0.2": 231,
    "winners_share=0.4": 232,
    "top=12,winners_share=0.2": 278,
    "top=12": 277,
    "top=12,winners_share=0.4": 278
   },
   "2024": {
    "base": 340,
    "top=8,winners_share=0.2": 273,
    "top=8": 272,
    "top=8,winners_share=0.4": 270,
    "winners_share=0.2": 338,
    "winners_share=0.4": 338,
    "top=12,winners_share=0.2": 405,
    "top=12": 405,
    "top=12,winners_share=0.4": 406
   },
   "2025": {
    "base": 451,
    "top=8,winners_share=0.2": 359,
    "top=8": 359,
    "top=8,winners_share=0.4": 357,
    "winners_share=0.2": 447,
    "winners_share=0.4": 448,
    "top=12,winners_share=0.2": 537,
    "top=12": 539,
    "top=12,winners_share=0.4": 541
   }
  }
 },
 "sensitivity": {
  "base": 0.1187,
  "top=8,winners_share=0.2": 0.0769,
  "top=8": 0.1115,
  "top=8,winners_share=0.4": 0.0833,
  "winners_share=0.2": 0.0888,
  "winners_share=0.4": 0.0875,
  "top=12,winners_share=0.2": 0.0875,
  "top=12": 0.0976,
  "top=12,winners_share=0.4": 0.0895
 },
 "pbo": {
  "pbo": 0.4841,
  "splits": 252,
  "median_logit": 0.4055
 },
 "halves": {
  "top100": 0.0358,
  "next100": 0.2604
 },
 "top5_symbols": [
  "LAURUSLABS",
  "ADANIENT",
  "ADANIGREEN",
  "SALASAR",
  "DIXON"
 ],
 "suspect_windows": {
  "trades_dropped": 5,
  "their_avg_r_net": -1.0559,
  "avg_r_net_if_kept": 0.1072
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
