# frog_in_pan@1: revision_validation stage

Experiment E00240, 2026-11-11. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0194 | yes |
| costs x2.0 | avg net R > 0 | 0.093 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.1166 | yes |
| walk-forward out of sample | avg net R > 0 | 0.0732 | yes |
| positive years (base rules) | >= 3 of 5 | 3 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.3452 | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.0318, 'next100': 0.3025} | yes |
| without the 5 best stocks | avg net R > 0 | 0.0535 | yes |

```json
{
 "base": {
  "trades": 504,
  "win_rate": 0.4901,
  "avg_r": 0.1714,
  "avg_r_net": 0.1322,
  "sum_r_net": 66.65,
  "profit_factor": 1.355,
  "max_drawdown_r": 29.66,
  "net_inr": 65737.86,
  "costs_inr": 18468.25,
  "avg_hold_days": 24.9,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.6533
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.2412
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.3013
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3348
   },
   "2024": {
    "trades": 110,
    "avg_r_net": -0.1906
   },
   "2025": {
    "trades": 46,
    "avg_r_net": 0.2219
   }
  },
  "performance": {
   "trades": 504,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 0.822,
   "sortino": 1.81,
   "recovery_factor": 2.247,
   "worst_trade_r": -1.3766,
   "tail_loss_5pct_r": -1.0729,
   "worst_month_r": -8.447,
   "round_trips_per_year": 94.5,
   "turnover_inr_per_year": 1839761.0,
   "cost_to_gross_profit": 0.0738,
   "cost_to_total_gross": 0.2193,
   "exposure": 0.8014,
   "avg_open_positions": 6.699,
   "max_consecutive_losses": 12,
   "positive_months": 0.4219,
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
     "sum_r_net": 9.409,
     "net_inr": 9215.17
    },
    "2020-11": {
     "trades": 10,
     "sum_r_net": -1.177,
     "net_inr": -1203.69
    },
    "2020-12": {
     "trades": 11,
     "sum_r_net": 8.355,
     "net_inr": 7843.62
    },
    "2021-01": {
     "trades": 10,
     "sum_r_net": 6.194,
     "net_inr": 5835.15
    },
    "2021-02": {
     "trades": 8,
     "sum_r_net": 4.409,
     "net_inr": 4085.1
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
     "sum_r_net": 0.598,
     "net_inr": 559.89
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
     "sum_r_net": 16.862,
     "net_inr": 16430.03
    },
    "2023-07": {
     "trades": 10,
     "sum_r_net": 10.754,
     "net_inr": 10401.82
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
     "trades": 8,
     "sum_r_net": -0.225,
     "net_inr": -442.15
    },
    "2025-07": {
     "trades": 16,
     "sum_r_net": 6.745,
     "net_inr": 6506.7
    },
    "2025-08": {
     "trades": 6,
     "sum_r_net": 0.219,
     "net_inr": 569.66
    },
    "2025-09": {
     "trades": 8,
     "sum_r_net": 0.166,
     "net_inr": 266.06
    },
    "2025-10": {
     "trades": 7,
     "sum_r_net": 4.347,
     "net_inr": 4320.29
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.1322,
  "lower": 0.0194,
  "upper": 0.2422,
  "p_le_0": 0.0296,
  "blocks": 56
 },
 "stress_costs": {
  "trades": 504,
  "win_rate": 0.4762,
  "avg_r": 0.1714,
  "avg_r_net": 0.093,
  "sum_r_net": 46.88,
  "profit_factor": 1.237,
  "max_drawdown_r": 33.32,
  "net_inr": 47269.61,
  "costs_inr": 36936.5,
  "avg_hold_days": 24.9,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.6188
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.2051
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.3423
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.2912
   },
   "2024": {
    "trades": 110,
    "avg_r_net": -0.2279
   },
   "2025": {
    "trades": 46,
    "avg_r_net": 0.1781
   }
  }
 },
 "stress_slippage": {
  "trades": 504,
  "win_rate": 0.4841,
  "avg_r": 0.1556,
  "avg_r_net": 0.1166,
  "sum_r_net": 58.78,
  "profit_factor": 1.31,
  "max_drawdown_r": 30.83,
  "net_inr": 59148.48,
  "costs_inr": 18410.91,
  "avg_hold_days": 24.9,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.6378
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.2276
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.3142
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3143
   },
   "2024": {
    "trades": 110,
    "avg_r_net": -0.2036
   },
   "2025": {
    "trades": 46,
    "avg_r_net": 0.2023
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 504,
  "win_rate": 0.4802,
  "avg_r": 0.1333,
  "avg_r_net": 0.0947,
  "sum_r_net": 47.72,
  "profit_factor": 1.247,
  "max_drawdown_r": 32.46,
  "net_inr": 48405.41,
  "costs_inr": 18282.92,
  "avg_hold_days": 24.9,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.6167
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.208
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.3325
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.2857
   },
   "2024": {
    "trades": 110,
    "avg_r_net": -0.2217
   },
   "2025": {
    "trades": 46,
    "avg_r_net": 0.1747
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "top=12",
   "2022": "top=8",
   "2023": "top=8",
   "2024": "top=8",
   "2025": "top=8"
  },
  "oos": {
   "trades": 411,
   "win_rate": 0.472,
   "avg_r": 0.1126,
   "avg_r_net": 0.0732,
   "sum_r_net": 30.08,
   "profit_factor": 1.19,
   "max_drawdown_r": 29.04,
   "net_inr": 30073.4,
   "costs_inr": 15189.7,
   "avg_hold_days": 24.9,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 143,
     "avg_r_net": 0.2139
    },
    "2022": {
     "trades": 55,
     "avg_r_net": -0.3187
    },
    "2023": {
     "trades": 88,
     "avg_r_net": 0.2885
    },
    "2024": {
     "trades": 87,
     "avg_r_net": -0.1824
    },
    "2025": {
     "trades": 38,
     "avg_r_net": 0.1976
    }
   }
  },
  "base_by_year": {
   "2021": 0.2412,
   "2022": -0.3013,
   "2023": 0.3348,
   "2024": -0.1906,
   "2025": 0.2219
  }
 },
 "sensitivity": {
  "base": 0.1322,
  "top=8,winners_share=0.2": 0.0819,
  "top=8": 0.1357,
  "top=8,winners_share=0.4": 0.092,
  "winners_share=0.2": 0.0982,
  "winners_share=0.4": 0.0803,
  "top=12,winners_share=0.2": 0.0905,
  "top=12": 0.1284,
  "top=12,winners_share=0.4": 0.093
 },
 "pbo": {
  "pbo": 0.3452,
  "splits": 252,
  "median_logit": 0.4055
 },
 "halves": {
  "top100": 0.0318,
  "next100": 0.3025
 },
 "top5_symbols": [
  "LAURUSLABS",
  "ADANIENT",
  "SALASAR",
  "ADANIGREEN",
  "DIXON"
 ],
 "suspect_windows": {
  "trades_dropped": 5,
  "their_avg_r_net": -1.0559,
  "avg_r_net_if_kept": 0.1206
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
