# momentum_12_1@2: revision_validation stage

Experiment E00389, 2026-12-12. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0711 | yes |
| costs x2.0 | avg net R > 0 | 0.1473 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.1688 | yes |
| walk-forward out of sample | avg net R > 0 | 0.0902 | yes |
| positive years (base rules) | >= 3 of 5 | 3 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.9206 | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.1005, 'next100': 0.2488} | yes |
| without the 5 best stocks | avg net R > 0 | 0.1207 | yes |

```json
{
 "base": {
  "trades": 508,
  "win_rate": 0.4961,
  "avg_r": 0.2148,
  "avg_r_net": 0.1811,
  "sum_r_net": 92.0,
  "profit_factor": 1.499,
  "max_drawdown_r": 20.99,
  "net_inr": 86699.25,
  "costs_inr": 16103.21,
  "avg_hold_days": 25.3,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.672
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.1828
   },
   "2022": {
    "trades": 70,
    "avg_r_net": -0.0713
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3575
   },
   "2024": {
    "trades": 113,
    "avg_r_net": -0.0513
   },
   "2025": {
    "trades": 46,
    "avg_r_net": 0.1761
   }
  },
  "performance": {
   "trades": 508,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 1.139,
   "sortino": 2.551,
   "recovery_factor": 4.382,
   "worst_trade_r": -1.3796,
   "tail_loss_5pct_r": -1.1214,
   "worst_month_r": -8.302,
   "round_trips_per_year": 95.2,
   "turnover_inr_per_year": 1421262.0,
   "cost_to_gross_profit": 0.0596,
   "cost_to_total_gross": 0.1566,
   "exposure": 0.8122,
   "avg_open_positions": 6.849,
   "max_consecutive_losses": 16,
   "positive_months": 0.5156,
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
     "sum_r_net": 12.503,
     "net_inr": 12557.69
    },
    "2020-10": {
     "trades": 11,
     "sum_r_net": 8.234,
     "net_inr": 7736.92
    },
    "2020-11": {
     "trades": 9,
     "sum_r_net": -1.369,
     "net_inr": -1372.19
    },
    "2020-12": {
     "trades": 13,
     "sum_r_net": 8.012,
     "net_inr": 7309.5
    },
    "2021-01": {
     "trades": 7,
     "sum_r_net": 5.18,
     "net_inr": 4316.85
    },
    "2021-02": {
     "trades": 10,
     "sum_r_net": -1.589,
     "net_inr": -1983.59
    },
    "2021-03": {
     "trades": 10,
     "sum_r_net": 7.28,
     "net_inr": 7021.63
    },
    "2021-04": {
     "trades": 9,
     "sum_r_net": 5.069,
     "net_inr": 5069.88
    },
    "2021-05": {
     "trades": 12,
     "sum_r_net": 1.037,
     "net_inr": 852.29
    },
    "2021-06": {
     "trades": 11,
     "sum_r_net": 3.648,
     "net_inr": 3629.61
    },
    "2021-07": {
     "trades": 10,
     "sum_r_net": 6.075,
     "net_inr": 5885.12
    },
    "2021-08": {
     "trades": 13,
     "sum_r_net": -3.938,
     "net_inr": -3919.78
    },
    "2021-09": {
     "trades": 6,
     "sum_r_net": 0.094,
     "net_inr": -327.75
    },
    "2021-10": {
     "trades": 8,
     "sum_r_net": -0.803,
     "net_inr": -1441.9
    },
    "2021-11": {
     "trades": 11,
     "sum_r_net": 0.863,
     "net_inr": 908.67
    },
    "2021-12": {
     "trades": 9,
     "sum_r_net": -1.763,
     "net_inr": -1847.57
    },
    "2022-01": {
     "trades": 12,
     "sum_r_net": 3.709,
     "net_inr": 3706.52
    },
    "2022-02": {
     "trades": 13,
     "sum_r_net": -1.917,
     "net_inr": -1597.41
    },
    "2022-03": {
     "trades": 4,
     "sum_r_net": -0.675,
     "net_inr": -663.96
    },
    "2022-04": {
     "trades": 4,
     "sum_r_net": -4.141,
     "net_inr": -4037.49
    },
    "2022-05": {
     "trades": 6,
     "sum_r_net": 3.337,
     "net_inr": 3200.55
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
     "sum_r_net": 6.161,
     "net_inr": 5504.93
    },
    "2022-10": {
     "trades": 5,
     "sum_r_net": 0.874,
     "net_inr": 982.37
    },
    "2022-11": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2022-12": {
     "trades": 19,
     "sum_r_net": -4.304,
     "net_inr": -4086.8
    },
    "2023-01": {
     "trades": 3,
     "sum_r_net": -2.241,
     "net_inr": -2183.83
    },
    "2023-02": {
     "trades": 11,
     "sum_r_net": -1.558,
     "net_inr": -1557.49
    },
    "2023-03": {
     "trades": 10,
     "sum_r_net": -3.47,
     "net_inr": -3343.1
    },
    "2023-04": {
     "trades": 7,
     "sum_r_net": 0.953,
     "net_inr": 939.6
    },
    "2023-05": {
     "trades": 1,
     "sum_r_net": -1.044,
     "net_inr": -989.42
    },
    "2023-06": {
     "trades": 10,
     "sum_r_net": 11.216,
     "net_inr": 10986.79
    },
    "2023-07": {
     "trades": 10,
     "sum_r_net": 6.929,
     "net_inr": 6909.36
    },
    "2023-08": {
     "trades": 10,
     "sum_r_net": 12.638,
     "net_inr": 12284.82
    },
    "2023-09": {
     "trades": 14,
     "sum_r_net": 0.004,
     "net_inr": -14.99
    },
    "2023-10": {
     "trades": 8,
     "sum_r_net": 2.057,
     "net_inr": 2161.42
    },
    "2023-11": {
     "trades": 7,
     "sum_r_net": 3.109,
     "net_inr": 3041.35
    },
    "2023-12": {
     "trades": 11,
     "sum_r_net": 6.895,
     "net_inr": 6674.15
    },
    "2024-01": {
     "trades": 9,
     "sum_r_net": 3.664,
     "net_inr": 3726.92
    },
    "2024-02": {
     "trades": 15,
     "sum_r_net": 5.919,
     "net_inr": 5907.82
    },
    "2024-03": {
     "trades": 13,
     "sum_r_net": -8.302,
     "net_inr": -8036.68
    },
    "2024-04": {
     "trades": 2,
     "sum_r_net": 0.082,
     "net_inr": 73.85
    },
    "2024-05": {
     "trades": 16,
     "sum_r_net": 1.373,
     "net_inr": 1373.23
    },
    "2024-06": {
     "trades": 9,
     "sum_r_net": 0.854,
     "net_inr": 511.09
    },
    "2024-07": {
     "trades": 6,
     "sum_r_net": -2.271,
     "net_inr": -2246.95
    },
    "2024-08": {
     "trades": 9,
     "sum_r_net": 8.332,
     "net_inr": 8329.07
    },
    "2024-09": {
     "trades": 11,
     "sum_r_net": -1.147,
     "net_inr": -1909.68
    },
    "2024-10": {
     "trades": 12,
     "sum_r_net": -3.584,
     "net_inr": -3427.16
    },
    "2024-11": {
     "trades": 9,
     "sum_r_net": -6.955,
     "net_inr": -6644.9
    },
    "2024-12": {
     "trades": 6,
     "sum_r_net": -3.853,
     "net_inr": -3575.09
    },
    "2025-01": {
     "trades": 5,
     "sum_r_net": 3.761,
     "net_inr": 3484.64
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
     "trades": 10,
     "sum_r_net": 3.868,
     "net_inr": 3561.65
    },
    "2025-07": {
     "trades": 13,
     "sum_r_net": -2.705,
     "net_inr": -2628.86
    },
    "2025-08": {
     "trades": 7,
     "sum_r_net": -0.074,
     "net_inr": 46.31
    },
    "2025-09": {
     "trades": 9,
     "sum_r_net": 6.084,
     "net_inr": 5694.49
    },
    "2025-10": {
     "trades": 7,
     "sum_r_net": 0.93,
     "net_inr": 914.88
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.1811,
  "lower": 0.0711,
  "upper": 0.2935,
  "p_le_0": 0.0034,
  "blocks": 55
 },
 "stress_costs": {
  "trades": 508,
  "win_rate": 0.4803,
  "avg_r": 0.2148,
  "avg_r_net": 0.1473,
  "sum_r_net": 74.85,
  "profit_factor": 1.389,
  "max_drawdown_r": 24.05,
  "net_inr": 70596.04,
  "costs_inr": 32206.42,
  "avg_hold_days": 25.3,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.6384
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.1492
   },
   "2022": {
    "trades": 70,
    "avg_r_net": -0.1052
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3226
   },
   "2024": {
    "trades": 113,
    "avg_r_net": -0.0823
   },
   "2025": {
    "trades": 46,
    "avg_r_net": 0.1378
   }
  }
 },
 "stress_slippage": {
  "trades": 508,
  "win_rate": 0.4921,
  "avg_r": 0.2025,
  "avg_r_net": 0.1688,
  "sum_r_net": 85.78,
  "profit_factor": 1.461,
  "max_drawdown_r": 21.86,
  "net_inr": 81685.73,
  "costs_inr": 16067.87,
  "avg_hold_days": 25.3,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.6575
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.1709
   },
   "2022": {
    "trades": 70,
    "avg_r_net": -0.0822
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3431
   },
   "2024": {
    "trades": 113,
    "avg_r_net": -0.061
   },
   "2025": {
    "trades": 46,
    "avg_r_net": 0.1626
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 508,
  "win_rate": 0.4862,
  "avg_r": 0.1852,
  "avg_r_net": 0.1517,
  "sum_r_net": 77.07,
  "profit_factor": 1.409,
  "max_drawdown_r": 23.11,
  "net_inr": 72272.47,
  "costs_inr": 15998.28,
  "avg_hold_days": 25.3,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.6371
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.1548
   },
   "2022": {
    "trades": 70,
    "avg_r_net": -0.0975
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3226
   },
   "2024": {
    "trades": 113,
    "avg_r_net": -0.0749
   },
   "2025": {
    "trades": 46,
    "avg_r_net": 0.1436
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "top=8",
   "2022": "top=12",
   "2023": "lookback=189,top=8",
   "2024": "lookback=189,top=8",
   "2025": "lookback=315"
  },
  "oos": {
   "trades": 403,
   "win_rate": 0.4467,
   "avg_r": 0.1239,
   "avg_r_net": 0.0902,
   "sum_r_net": 36.37,
   "profit_factor": 1.231,
   "max_drawdown_r": 18.04,
   "net_inr": 36267.61,
   "costs_inr": 12617.6,
   "avg_hold_days": 25.3,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 95,
     "avg_r_net": 0.1273
    },
    "2022": {
     "trades": 83,
     "avg_r_net": -0.0376
    },
    "2023": {
     "trades": 88,
     "avg_r_net": 0.416
    },
    "2024": {
     "trades": 93,
     "avg_r_net": -0.0553
    },
    "2025": {
     "trades": 44,
     "avg_r_net": -0.0925
    }
   }
  },
  "base_by_year": {
   "2021": 0.1828,
   "2022": -0.0713,
   "2023": 0.3575,
   "2024": -0.0513,
   "2025": 0.1761
  },
  "eligible_training_trades": {
   "2021": {
    "base": 44,
    "lookback=189,top=8": 36,
    "lookback=189": 45,
    "lookback=189,top=12": 53,
    "top=8": 36,
    "top=12": 53,
    "lookback=315,top=8": 36,
    "lookback=315": 43,
    "lookback=315,top=12": 52
   },
   "2022": {
    "base": 160,
    "lookback=189,top=8": 127,
    "lookback=189": 159,
    "lookback=189,top=12": 191,
    "top=8": 127,
    "top=12": 191,
    "lookback=315,top=8": 128,
    "lookback=315": 159,
    "lookback=315,top=12": 191
   },
   "2023": {
    "base": 238,
    "lookback=189,top=8": 189,
    "lookback=189": 237,
    "lookback=189,top=12": 285,
    "top=8": 191,
    "top=12": 283,
    "lookback=315,top=8": 190,
    "lookback=315": 236,
    "lookback=315,top=12": 282
   },
   "2024": {
    "base": 340,
    "lookback=189,top=8": 273,
    "lookback=189": 341,
    "lookback=189,top=12": 409,
    "top=8": 272,
    "top=12": 407,
    "lookback=315,top=8": 272,
    "lookback=315": 338,
    "lookback=315,top=12": 406
   },
   "2025": {
    "base": 457,
    "lookback=189,top=8": 367,
    "lookback=189": 459,
    "lookback=189,top=12": 550,
    "top=8": 365,
    "top=12": 546,
    "lookback=315,top=8": 366,
    "lookback=315": 456,
    "lookback=315,top=12": 546
   }
  }
 },
 "sensitivity": {
  "base": 0.1811,
  "lookback=189,top=8": 0.2023,
  "lookback=189": 0.1851,
  "lookback=189,top=12": 0.1988,
  "top=8": 0.1644,
  "top=12": 0.2019,
  "lookback=315,top=8": 0.1853,
  "lookback=315": 0.1908,
  "lookback=315,top=12": 0.1869
 },
 "pbo": {
  "pbo": 0.9206,
  "splits": 252,
  "median_logit": -1.3863
 },
 "halves": {
  "top100": 0.1005,
  "next100": 0.2488
 },
 "top5_symbols": [
  "ALKYLAMINE",
  "IRCON",
  "ADANIGREEN",
  "RAMASTEEL",
  "DIXON"
 ],
 "suspect_windows": {
  "trades_dropped": 4,
  "their_avg_r_net": -1.0576,
  "avg_r_net_if_kept": 0.1714
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
