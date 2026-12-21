# trend_pullback@1: revision_validation stage

Experiment E00539, 2026-12-14. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0256 | yes |
| costs x2.0 | avg net R > 0 | 0.0932 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.1205 | yes |
| walk-forward out of sample | avg net R > 0 | 0.0659 | yes |
| positive years (base rules) | >= 3 of 5 | 4 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.8373 | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.1256, 'next100': 0.1625} | yes |
| without the 5 best stocks | avg net R > 0 | 0.0955 | yes |

```json
{
 "base": {
  "trades": 311,
  "win_rate": 0.5305,
  "avg_r": 0.1946,
  "avg_r_net": 0.1439,
  "sum_r_net": 44.75,
  "profit_factor": 1.472,
  "max_drawdown_r": 15.39,
  "net_inr": 42731.2,
  "costs_inr": 15019.03,
  "avg_hold_days": 11.8,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 26,
    "avg_r_net": 0.4154
   },
   "2021": {
    "trades": 82,
    "avg_r_net": 0.0443
   },
   "2022": {
    "trades": 38,
    "avg_r_net": -0.1097
   },
   "2023": {
    "trades": 54,
    "avg_r_net": 0.1821
   },
   "2024": {
    "trades": 83,
    "avg_r_net": 0.2149
   },
   "2025": {
    "trades": 28,
    "avg_r_net": 0.2435
   }
  },
  "performance": {
   "trades": 311,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 0.808,
   "sortino": 1.963,
   "recovery_factor": 2.907,
   "worst_trade_r": -1.3981,
   "tail_loss_5pct_r": -1.1073,
   "worst_month_r": -5.413,
   "round_trips_per_year": 58.3,
   "turnover_inr_per_year": 1760627.0,
   "cost_to_gross_profit": 0.106,
   "cost_to_total_gross": 0.2601,
   "exposure": 0.5762,
   "avg_open_positions": 2.043,
   "max_consecutive_losses": 9,
   "positive_months": 0.4219,
   "monthly": {
    "2020-07": {
     "trades": 1,
     "sum_r_net": -1.037,
     "net_inr": -884.93
    },
    "2020-08": {
     "trades": 4,
     "sum_r_net": 2.934,
     "net_inr": 2891.68
    },
    "2020-09": {
     "trades": 6,
     "sum_r_net": 1.265,
     "net_inr": 1242.37
    },
    "2020-10": {
     "trades": 4,
     "sum_r_net": -0.15,
     "net_inr": -159.59
    },
    "2020-11": {
     "trades": 1,
     "sum_r_net": 0.522,
     "net_inr": 510.87
    },
    "2020-12": {
     "trades": 1,
     "sum_r_net": -1.062,
     "net_inr": -1062.17
    },
    "2021-01": {
     "trades": 11,
     "sum_r_net": 6.11,
     "net_inr": 6009.68
    },
    "2021-02": {
     "trades": 24,
     "sum_r_net": 8.03,
     "net_inr": 7623.23
    },
    "2021-03": {
     "trades": 3,
     "sum_r_net": -2.605,
     "net_inr": -2241.27
    },
    "2021-04": {
     "trades": 6,
     "sum_r_net": 0.046,
     "net_inr": -540.9
    },
    "2021-05": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2021-06": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2021-07": {
     "trades": 6,
     "sum_r_net": 2.215,
     "net_inr": 2222.17
    },
    "2021-08": {
     "trades": 12,
     "sum_r_net": -0.001,
     "net_inr": -24.33
    },
    "2021-09": {
     "trades": 5,
     "sum_r_net": 1.845,
     "net_inr": 1839.41
    },
    "2021-10": {
     "trades": 8,
     "sum_r_net": -3.723,
     "net_inr": -3489.61
    },
    "2021-11": {
     "trades": 15,
     "sum_r_net": -1.897,
     "net_inr": -1995.26
    },
    "2021-12": {
     "trades": 1,
     "sum_r_net": 1.937,
     "net_inr": 1820.1
    },
    "2022-01": {
     "trades": 1,
     "sum_r_net": 0.58,
     "net_inr": 549.31
    },
    "2022-02": {
     "trades": 8,
     "sum_r_net": -5.413,
     "net_inr": -5231.84
    },
    "2022-03": {
     "trades": 2,
     "sum_r_net": 0.272,
     "net_inr": 287.63
    },
    "2022-04": {
     "trades": 1,
     "sum_r_net": -1.045,
     "net_inr": -1036.02
    },
    "2022-05": {
     "trades": 2,
     "sum_r_net": -2.095,
     "net_inr": -2018.57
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
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2022-09": {
     "trades": 1,
     "sum_r_net": -1.062,
     "net_inr": -1059.16
    },
    "2022-10": {
     "trades": 6,
     "sum_r_net": 5.071,
     "net_inr": 5022.94
    },
    "2022-11": {
     "trades": 2,
     "sum_r_net": -1.499,
     "net_inr": -1470.24
    },
    "2022-12": {
     "trades": 4,
     "sum_r_net": -2.832,
     "net_inr": -2610.48
    },
    "2023-01": {
     "trades": 13,
     "sum_r_net": 3.532,
     "net_inr": 3528.2
    },
    "2023-02": {
     "trades": 2,
     "sum_r_net": -0.301,
     "net_inr": -303.87
    },
    "2023-03": {
     "trades": 3,
     "sum_r_net": -2.599,
     "net_inr": -2571.72
    },
    "2023-04": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2023-05": {
     "trades": 1,
     "sum_r_net": -0.027,
     "net_inr": -27.21
    },
    "2023-06": {
     "trades": 2,
     "sum_r_net": -0.497,
     "net_inr": -533.67
    },
    "2023-07": {
     "trades": 3,
     "sum_r_net": -1.299,
     "net_inr": -1222.27
    },
    "2023-08": {
     "trades": 12,
     "sum_r_net": 4.526,
     "net_inr": 4539.55
    },
    "2023-09": {
     "trades": 2,
     "sum_r_net": 1.623,
     "net_inr": 1624.29
    },
    "2023-10": {
     "trades": 7,
     "sum_r_net": -0.705,
     "net_inr": -563.95
    },
    "2023-11": {
     "trades": 17,
     "sum_r_net": 7.938,
     "net_inr": 7747.11
    },
    "2023-12": {
     "trades": 1,
     "sum_r_net": 0.541,
     "net_inr": 521.17
    },
    "2024-01": {
     "trades": 3,
     "sum_r_net": -0.119,
     "net_inr": -133.87
    },
    "2024-02": {
     "trades": 8,
     "sum_r_net": 6.416,
     "net_inr": 6032.27
    },
    "2024-03": {
     "trades": 5,
     "sum_r_net": -3.416,
     "net_inr": -3499.5
    },
    "2024-04": {
     "trades": 17,
     "sum_r_net": 12.655,
     "net_inr": 12452.4
    },
    "2024-05": {
     "trades": 8,
     "sum_r_net": -0.658,
     "net_inr": -651.21
    },
    "2024-06": {
     "trades": 10,
     "sum_r_net": 2.282,
     "net_inr": 1742.17
    },
    "2024-07": {
     "trades": 3,
     "sum_r_net": -0.187,
     "net_inr": 85.08
    },
    "2024-08": {
     "trades": 12,
     "sum_r_net": 1.418,
     "net_inr": 1188.68
    },
    "2024-09": {
     "trades": 2,
     "sum_r_net": 0.483,
     "net_inr": 482.35
    },
    "2024-10": {
     "trades": 12,
     "sum_r_net": 0.041,
     "net_inr": -158.78
    },
    "2024-11": {
     "trades": 4,
     "sum_r_net": -0.839,
     "net_inr": -769.8
    },
    "2024-12": {
     "trades": 1,
     "sum_r_net": 0.716,
     "net_inr": 704.16
    },
    "2025-01": {
     "trades": 1,
     "sum_r_net": -1.05,
     "net_inr": -1007.39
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
     "sum_r_net": -0.677,
     "net_inr": -678.25
    },
    "2025-06": {
     "trades": 1,
     "sum_r_net": -0.728,
     "net_inr": -685.33
    },
    "2025-07": {
     "trades": 6,
     "sum_r_net": 4.328,
     "net_inr": 4185.26
    },
    "2025-08": {
     "trades": 9,
     "sum_r_net": 1.119,
     "net_inr": 839.29
    },
    "2025-09": {
     "trades": 3,
     "sum_r_net": -0.756,
     "net_inr": -782.22
    },
    "2025-10": {
     "trades": 6,
     "sum_r_net": 4.584,
     "net_inr": 4453.24
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.1439,
  "lower": 0.0256,
  "upper": 0.2507,
  "p_le_0": 0.0238,
  "blocks": 55
 },
 "stress_costs": {
  "trades": 311,
  "win_rate": 0.5177,
  "avg_r": 0.1946,
  "avg_r_net": 0.0932,
  "sum_r_net": 28.99,
  "profit_factor": 1.284,
  "max_drawdown_r": 19.86,
  "net_inr": 27712.17,
  "costs_inr": 30038.06,
  "avg_hold_days": 11.8,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 26,
    "avg_r_net": 0.368
   },
   "2021": {
    "trades": 82,
    "avg_r_net": -0.0033
   },
   "2022": {
    "trades": 38,
    "avg_r_net": -0.1579
   },
   "2023": {
    "trades": 54,
    "avg_r_net": 0.1248
   },
   "2024": {
    "trades": 83,
    "avg_r_net": 0.1673
   },
   "2025": {
    "trades": 28,
    "avg_r_net": 0.1809
   }
  }
 },
 "stress_slippage": {
  "trades": 311,
  "win_rate": 0.5305,
  "avg_r": 0.1708,
  "avg_r_net": 0.1205,
  "sum_r_net": 37.47,
  "profit_factor": 1.387,
  "max_drawdown_r": 17.09,
  "net_inr": 35694.84,
  "costs_inr": 14856.38,
  "avg_hold_days": 11.8,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 26,
    "avg_r_net": 0.3907
   },
   "2021": {
    "trades": 82,
    "avg_r_net": 0.0243
   },
   "2022": {
    "trades": 38,
    "avg_r_net": -0.1285
   },
   "2023": {
    "trades": 54,
    "avg_r_net": 0.1548
   },
   "2024": {
    "trades": 83,
    "avg_r_net": 0.1927
   },
   "2025": {
    "trades": 28,
    "avg_r_net": 0.2091
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 311,
  "win_rate": 0.508,
  "avg_r": 0.1378,
  "avg_r_net": 0.0881,
  "sum_r_net": 27.39,
  "profit_factor": 1.274,
  "max_drawdown_r": 19.4,
  "net_inr": 25972.35,
  "costs_inr": 14690.41,
  "avg_hold_days": 11.8,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 26,
    "avg_r_net": 0.3571
   },
   "2021": {
    "trades": 82,
    "avg_r_net": -0.0037
   },
   "2022": {
    "trades": 38,
    "avg_r_net": -0.1534
   },
   "2023": {
    "trades": 54,
    "avg_r_net": 0.1169
   },
   "2024": {
    "trades": 83,
    "avg_r_net": 0.1613
   },
   "2025": {
    "trades": 28,
    "avg_r_net": 0.1624
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "atr_stop=2.5,rsi_level=45.0",
   "2022": "atr_stop=1.5",
   "2023": "atr_stop=1.5",
   "2024": "atr_stop=2.5",
   "2025": "atr_stop=1.5"
  },
  "oos": {
   "trades": 684,
   "win_rate": 0.4985,
   "avg_r": 0.1134,
   "avg_r_net": 0.0659,
   "sum_r_net": 45.06,
   "profit_factor": 1.208,
   "max_drawdown_r": 28.29,
   "net_inr": 43132.49,
   "costs_inr": 31063.28,
   "avg_hold_days": 11.8,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 481,
     "avg_r_net": 0.0486
    },
    "2022": {
     "trades": 38,
     "avg_r_net": -0.0795
    },
    "2023": {
     "trades": 54,
     "avg_r_net": 0.1275
    },
    "2024": {
     "trades": 81,
     "avg_r_net": 0.1496
    },
    "2025": {
     "trades": 30,
     "avg_r_net": 0.1907
    }
   }
  },
  "base_by_year": {
   "2021": 0.0443,
   "2022": -0.1097,
   "2023": 0.1821,
   "2024": 0.2149,
   "2025": 0.2435
  },
  "eligible_training_trades": {
   "2021": {
    "base": 17,
    "atr_stop=1.5,rsi_level=35.0": 3,
    "atr_stop=1.5": 18,
    "atr_stop=1.5,rsi_level=45.0": 145,
    "rsi_level=35.0": 3,
    "rsi_level=45.0": 139,
    "atr_stop=2.5,rsi_level=35.0": 3,
    "atr_stop=2.5": 17,
    "atr_stop=2.5,rsi_level=45.0": 137
   },
   "2022": {
    "base": 108,
    "atr_stop=1.5,rsi_level=35.0": 5,
    "atr_stop=1.5": 109,
    "atr_stop=1.5,rsi_level=45.0": 683,
    "rsi_level=35.0": 5,
    "rsi_level=45.0": 654,
    "atr_stop=2.5,rsi_level=35.0": 5,
    "atr_stop=2.5": 108,
    "atr_stop=2.5,rsi_level=45.0": 642
   },
   "2023": {
    "base": 135,
    "atr_stop=1.5,rsi_level=35.0": 6,
    "atr_stop=1.5": 136,
    "atr_stop=1.5,rsi_level=45.0": 873,
    "rsi_level=35.0": 6,
    "rsi_level=45.0": 839,
    "atr_stop=2.5,rsi_level=35.0": 6,
    "atr_stop=2.5": 135,
    "atr_stop=2.5,rsi_level=45.0": 825
   },
   "2024": {
    "base": 198,
    "atr_stop=1.5,rsi_level=35.0": 13,
    "atr_stop=1.5": 199,
    "atr_stop=1.5,rsi_level=45.0": 1198,
    "rsi_level=35.0": 13,
    "rsi_level=45.0": 1159,
    "atr_stop=2.5,rsi_level=35.0": 13,
    "atr_stop=2.5": 198,
    "atr_stop=2.5,rsi_level=45.0": 1138
   },
   "2025": {
    "base": 283,
    "atr_stop=1.5,rsi_level=35.0": 19,
    "atr_stop=1.5": 284,
    "atr_stop=1.5,rsi_level=45.0": 1688,
    "rsi_level=35.0": 19,
    "rsi_level=45.0": 1635,
    "atr_stop=2.5,rsi_level=35.0": 19,
    "atr_stop=2.5": 281,
    "atr_stop=2.5,rsi_level=45.0": 1604
   }
  }
 },
 "sensitivity": {
  "base": 0.1439,
  "atr_stop=1.5,rsi_level=35.0": 0.132,
  "atr_stop=1.5": 0.1488,
  "atr_stop=1.5,rsi_level=45.0": 0.0293,
  "rsi_level=35.0": 0.1376,
  "rsi_level=45.0": 0.029,
  "atr_stop=2.5,rsi_level=35.0": 0.096,
  "atr_stop=2.5": 0.1259,
  "atr_stop=2.5,rsi_level=45.0": 0.0362
 },
 "pbo": {
  "pbo": 0.8373,
  "splits": 252,
  "median_logit": -0.4055
 },
 "halves": {
  "top100": 0.1256,
  "next100": 0.1625
 },
 "top5_symbols": [
  "RAMASTEEL",
  "TITAN",
  "AMBUJACEM",
  "APOLLOHOSP",
  "DIXON"
 ],
 "suspect_windows": {
  "trades_dropped": 0,
  "their_avg_r_net": null,
  "avg_r_net_if_kept": 0.1439
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
