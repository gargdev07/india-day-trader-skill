# high52_trend@2: revision_validation stage

Experiment E00374, 2026-12-12. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0473 | yes |
| costs x2.0 | avg net R > 0 | 0.0842 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.1091 | yes |
| walk-forward out of sample | avg net R > 0 | 0.0984 | yes |
| positive years (base rules) | >= 3 of 5 | 2 | **no** |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | None | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.0947, 'next100': 0.1581} | yes |
| without the 5 best stocks | avg net R > 0 | 0.0997 | yes |

```json
{
 "base": {
  "trades": 2849,
  "win_rate": 0.364,
  "avg_r": 0.1688,
  "avg_r_net": 0.1265,
  "sum_r_net": 360.35,
  "profit_factor": 1.361,
  "max_drawdown_r": 88.89,
  "net_inr": 354433.55,
  "costs_inr": 113432.29,
  "avg_hold_days": 22.3,
  "data_ended": 1,
  "by_year": {
   "2020": {
    "trades": 291,
    "avg_r_net": 0.3729
   },
   "2021": {
    "trades": 723,
    "avg_r_net": 0.1731
   },
   "2022": {
    "trades": 255,
    "avg_r_net": -0.1604
   },
   "2023": {
    "trades": 673,
    "avg_r_net": 0.3598
   },
   "2024": {
    "trades": 755,
    "avg_r_net": -0.0771
   },
   "2025": {
    "trades": 152,
    "avg_r_net": -0.1075
   }
  },
  "performance": {
   "trades": 2849,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 1.025,
   "sortino": 3.07,
   "recovery_factor": 4.054,
   "worst_trade_r": -2.2364,
   "tail_loss_5pct_r": -1.099,
   "worst_month_r": -27.019,
   "round_trips_per_year": 533.9,
   "turnover_inr_per_year": 11860618.0,
   "cost_to_gross_profit": 0.0846,
   "cost_to_total_gross": 0.2424,
   "exposure": 0.8871,
   "avg_open_positions": 34.089,
   "max_consecutive_losses": 25,
   "positive_months": 0.4531,
   "monthly": {
    "2020-07": {
     "trades": 5,
     "sum_r_net": -2.671,
     "net_inr": -2572.54
    },
    "2020-08": {
     "trades": 37,
     "sum_r_net": -0.22,
     "net_inr": 2.78
    },
    "2020-09": {
     "trades": 60,
     "sum_r_net": 26.691,
     "net_inr": 25991.9
    },
    "2020-10": {
     "trades": 47,
     "sum_r_net": 6.231,
     "net_inr": 6323.86
    },
    "2020-11": {
     "trades": 20,
     "sum_r_net": 0.977,
     "net_inr": 1027.0
    },
    "2020-12": {
     "trades": 61,
     "sum_r_net": 1.867,
     "net_inr": 2182.08
    },
    "2021-01": {
     "trades": 98,
     "sum_r_net": 30.881,
     "net_inr": 28967.2
    },
    "2021-02": {
     "trades": 54,
     "sum_r_net": 22.782,
     "net_inr": 21826.93
    },
    "2021-03": {
     "trades": 90,
     "sum_r_net": 32.698,
     "net_inr": 31634.72
    },
    "2021-04": {
     "trades": 37,
     "sum_r_net": 2.904,
     "net_inr": 3271.49
    },
    "2021-05": {
     "trades": 37,
     "sum_r_net": 23.414,
     "net_inr": 23491.34
    },
    "2021-06": {
     "trades": 67,
     "sum_r_net": 17.312,
     "net_inr": 16218.02
    },
    "2021-07": {
     "trades": 70,
     "sum_r_net": 23.284,
     "net_inr": 22312.65
    },
    "2021-08": {
     "trades": 70,
     "sum_r_net": 11.418,
     "net_inr": 9981.48
    },
    "2021-09": {
     "trades": 78,
     "sum_r_net": 30.158,
     "net_inr": 27835.7
    },
    "2021-10": {
     "trades": 93,
     "sum_r_net": 15.157,
     "net_inr": 15003.55
    },
    "2021-11": {
     "trades": 59,
     "sum_r_net": -4.302,
     "net_inr": -2530.85
    },
    "2021-12": {
     "trades": 16,
     "sum_r_net": -3.026,
     "net_inr": -2648.75
    },
    "2022-01": {
     "trades": 34,
     "sum_r_net": -14.881,
     "net_inr": -13431.72
    },
    "2022-02": {
     "trades": 22,
     "sum_r_net": -8.297,
     "net_inr": -7912.97
    },
    "2022-03": {
     "trades": 2,
     "sum_r_net": -1.879,
     "net_inr": -1619.31
    },
    "2022-04": {
     "trades": 36,
     "sum_r_net": -11.839,
     "net_inr": -11322.96
    },
    "2022-05": {
     "trades": 13,
     "sum_r_net": 9.261,
     "net_inr": 7994.22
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
     "trades": 15,
     "sum_r_net": -8.264,
     "net_inr": -7405.99
    },
    "2022-09": {
     "trades": 56,
     "sum_r_net": 8.905,
     "net_inr": 8642.45
    },
    "2022-10": {
     "trades": 14,
     "sum_r_net": -0.244,
     "net_inr": -164.96
    },
    "2022-11": {
     "trades": 35,
     "sum_r_net": -12.124,
     "net_inr": -10966.38
    },
    "2022-12": {
     "trades": 37,
     "sum_r_net": -2.425,
     "net_inr": -2157.13
    },
    "2023-01": {
     "trades": 19,
     "sum_r_net": -9.202,
     "net_inr": -8886.52
    },
    "2023-02": {
     "trades": 12,
     "sum_r_net": -5.991,
     "net_inr": -5791.93
    },
    "2023-03": {
     "trades": 15,
     "sum_r_net": -3.691,
     "net_inr": -3677.99
    },
    "2023-04": {
     "trades": 10,
     "sum_r_net": -4.279,
     "net_inr": -4081.88
    },
    "2023-05": {
     "trades": 32,
     "sum_r_net": -3.934,
     "net_inr": -3494.94
    },
    "2023-06": {
     "trades": 52,
     "sum_r_net": 30.425,
     "net_inr": 29558.98
    },
    "2023-07": {
     "trades": 71,
     "sum_r_net": 13.993,
     "net_inr": 13855.02
    },
    "2023-08": {
     "trades": 86,
     "sum_r_net": 16.902,
     "net_inr": 17351.1
    },
    "2023-09": {
     "trades": 95,
     "sum_r_net": 25.363,
     "net_inr": 24129.87
    },
    "2023-10": {
     "trades": 73,
     "sum_r_net": -16.924,
     "net_inr": -15664.92
    },
    "2023-11": {
     "trades": 30,
     "sum_r_net": 7.202,
     "net_inr": 7228.12
    },
    "2023-12": {
     "trades": 80,
     "sum_r_net": 16.189,
     "net_inr": 15610.02
    },
    "2024-01": {
     "trades": 123,
     "sum_r_net": 91.581,
     "net_inr": 89380.5
    },
    "2024-02": {
     "trades": 118,
     "sum_r_net": 69.667,
     "net_inr": 67088.89
    },
    "2024-03": {
     "trades": 72,
     "sum_r_net": 13.776,
     "net_inr": 13606.71
    },
    "2024-04": {
     "trades": 35,
     "sum_r_net": -10.628,
     "net_inr": -10286.97
    },
    "2024-05": {
     "trades": 91,
     "sum_r_net": -5.326,
     "net_inr": -6794.12
    },
    "2024-06": {
     "trades": 80,
     "sum_r_net": -27.019,
     "net_inr": -27561.85
    },
    "2024-07": {
     "trades": 93,
     "sum_r_net": 4.588,
     "net_inr": 2959.44
    },
    "2024-08": {
     "trades": 61,
     "sum_r_net": -6.379,
     "net_inr": -5059.82
    },
    "2024-09": {
     "trades": 55,
     "sum_r_net": 16.583,
     "net_inr": 15662.4
    },
    "2024-10": {
     "trades": 77,
     "sum_r_net": -15.6,
     "net_inr": -14005.64
    },
    "2024-11": {
     "trades": 19,
     "sum_r_net": -9.911,
     "net_inr": -9093.49
    },
    "2024-12": {
     "trades": 29,
     "sum_r_net": -8.337,
     "net_inr": -7676.13
    },
    "2025-01": {
     "trades": 16,
     "sum_r_net": -3.745,
     "net_inr": -3660.28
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
     "trades": 3,
     "sum_r_net": -2.54,
     "net_inr": -2325.24
    },
    "2025-05": {
     "trades": 17,
     "sum_r_net": -7.322,
     "net_inr": -6320.34
    },
    "2025-06": {
     "trades": 16,
     "sum_r_net": -5.992,
     "net_inr": -5912.96
    },
    "2025-07": {
     "trades": 33,
     "sum_r_net": -2.157,
     "net_inr": -1731.7
    },
    "2025-08": {
     "trades": 16,
     "sum_r_net": -1.192,
     "net_inr": -980.36
    },
    "2025-09": {
     "trades": 27,
     "sum_r_net": 4.161,
     "net_inr": 4773.83
    },
    "2025-10": {
     "trades": 30,
     "sum_r_net": 6.317,
     "net_inr": 6261.94
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.1265,
  "lower": 0.0473,
  "upper": 0.2021,
  "p_le_0": 0.0042,
  "blocks": 60
 },
 "stress_costs": {
  "trades": 2849,
  "win_rate": 0.3503,
  "avg_r": 0.1688,
  "avg_r_net": 0.0842,
  "sum_r_net": 239.9,
  "profit_factor": 1.223,
  "max_drawdown_r": 115.57,
  "net_inr": 241001.26,
  "costs_inr": 226864.58,
  "avg_hold_days": 22.3,
  "data_ended": 1,
  "by_year": {
   "2020": {
    "trades": 291,
    "avg_r_net": 0.3337
   },
   "2021": {
    "trades": 723,
    "avg_r_net": 0.1324
   },
   "2022": {
    "trades": 255,
    "avg_r_net": -0.2021
   },
   "2023": {
    "trades": 673,
    "avg_r_net": 0.3131
   },
   "2024": {
    "trades": 755,
    "avg_r_net": -0.1175
   },
   "2025": {
    "trades": 152,
    "avg_r_net": -0.1539
   }
  }
 },
 "stress_slippage": {
  "trades": 2849,
  "win_rate": 0.3577,
  "avg_r": 0.1511,
  "avg_r_net": 0.1091,
  "sum_r_net": 310.92,
  "profit_factor": 1.305,
  "max_drawdown_r": 97.57,
  "net_inr": 306546.57,
  "costs_inr": 112779.51,
  "avg_hold_days": 22.3,
  "data_ended": 1,
  "by_year": {
   "2020": {
    "trades": 291,
    "avg_r_net": 0.3557
   },
   "2021": {
    "trades": 723,
    "avg_r_net": 0.1565
   },
   "2022": {
    "trades": 255,
    "avg_r_net": -0.1747
   },
   "2023": {
    "trades": 673,
    "avg_r_net": 0.3374
   },
   "2024": {
    "trades": 755,
    "avg_r_net": -0.0919
   },
   "2025": {
    "trades": 152,
    "avg_r_net": -0.1245
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 2849,
  "win_rate": 0.3503,
  "avg_r": 0.1265,
  "avg_r_net": 0.0848,
  "sum_r_net": 241.5,
  "profit_factor": 1.23,
  "max_drawdown_r": 111.54,
  "net_inr": 237922.14,
  "costs_inr": 111768.45,
  "avg_hold_days": 22.3,
  "data_ended": 1,
  "by_year": {
   "2020": {
    "trades": 291,
    "avg_r_net": 0.3314
   },
   "2021": {
    "trades": 723,
    "avg_r_net": 0.1332
   },
   "2022": {
    "trades": 255,
    "avg_r_net": -0.195
   },
   "2023": {
    "trades": 673,
    "avg_r_net": 0.3062
   },
   "2024": {
    "trades": 755,
    "avg_r_net": -0.1126
   },
   "2025": {
    "trades": 152,
    "avg_r_net": -0.1483
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "base",
   "2022": "base",
   "2023": "base",
   "2024": "base",
   "2025": "base"
  },
  "oos": {
   "trades": 2558,
   "win_rate": 0.3514,
   "avg_r": 0.1411,
   "avg_r_net": 0.0984,
   "sum_r_net": 251.83,
   "profit_factor": 1.274,
   "max_drawdown_r": 88.89,
   "net_inr": 249890.37,
   "costs_inr": 102567.54,
   "avg_hold_days": 22.0,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 723,
     "avg_r_net": 0.1731
    },
    "2022": {
     "trades": 255,
     "avg_r_net": -0.1604
    },
    "2023": {
     "trades": 673,
     "avg_r_net": 0.3598
    },
    "2024": {
     "trades": 755,
     "avg_r_net": -0.0771
    },
    "2025": {
     "trades": 152,
     "avg_r_net": -0.1075
    }
   }
  },
  "base_by_year": {
   "2021": 0.1731,
   "2022": -0.1604,
   "2023": 0.3598,
   "2024": -0.0771,
   "2025": -0.1075
  },
  "eligible_training_trades": {
   "2021": {
    "base": 229
   },
   "2022": {
    "base": 998
   },
   "2023": {
    "base": 1262
   },
   "2024": {
    "base": 1837
   },
   "2025": {
    "base": 2690
   }
  }
 },
 "sensitivity": {
  "base": 0.1265
 },
 "pbo": {
  "pbo": null,
  "splits": 0,
  "median_logit": null
 },
 "halves": {
  "top100": 0.0947,
  "next100": 0.1581
 },
 "top5_symbols": [
  "ATGL",
  "BSE",
  "ADANIENT",
  "LAURUSLABS",
  "BAJAJ-AUTO"
 ],
 "suspect_windows": {
  "trades_dropped": 4,
  "their_avg_r_net": -4.7239,
  "avg_r_net_if_kept": 0.1197
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 1 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
