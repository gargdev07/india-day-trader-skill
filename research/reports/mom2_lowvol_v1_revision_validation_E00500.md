# mom2_lowvol@1: revision_validation stage

Experiment E00500, 2026-12-13. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.6456 | yes |
| costs x2.0 | avg net R > 0 | 0.9864 | yes |
| slippage 10.0 bps | avg net R > 0 | 1.0108 | yes |
| walk-forward out of sample | avg net R > 0 | 0.7403 | yes |
| positive years (base rules) | >= 3 of 5 | 5 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | reported only (protocol v22) | 0.8 | yes |
| both universe halves | avg net R > 0 | {'top100': 0.7623, 'next100': 1.2068} | yes |
| without the 5 best stocks | avg net R > 0 | 0.7361 | yes |

```json
{
 "base": {
  "trades": 347,
  "win_rate": 0.5706,
  "avg_r": 1.0659,
  "avg_r_net": 1.0262,
  "sum_r_net": 356.08,
  "profit_factor": 3.278,
  "max_drawdown_r": 35.96,
  "net_inr": 342757.01,
  "costs_inr": 13025.34,
  "avg_hold_days": 80.1,
  "data_ended": 14,
  "by_year": {
   "2020": {
    "trades": 36,
    "avg_r_net": 3.5398
   },
   "2021": {
    "trades": 53,
    "avg_r_net": 1.8433
   },
   "2022": {
    "trades": 64,
    "avg_r_net": 0.6893
   },
   "2023": {
    "trades": 69,
    "avg_r_net": 0.9695
   },
   "2024": {
    "trades": 61,
    "avg_r_net": 0.2157
   },
   "2025": {
    "trades": 64,
    "avg_r_net": 0.106
   }
  },
  "performance": {
   "trades": 347,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 1.825,
   "sortino": 6.273,
   "recovery_factor": 9.902,
   "worst_trade_r": -6.5413,
   "tail_loss_5pct_r": -3.2574,
   "worst_month_r": -20.341,
   "round_trips_per_year": 65.0,
   "turnover_inr_per_year": 1298491.0,
   "cost_to_gross_profit": 0.0261,
   "cost_to_total_gross": 0.0366,
   "exposure": 0.9995,
   "avg_open_positions": 14.43,
   "max_consecutive_losses": 9,
   "positive_months": 0.7812,
   "monthly": {
    "2020-07": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2020-08": {
     "trades": 6,
     "sum_r_net": 3.849,
     "net_inr": 3271.68
    },
    "2020-09": {
     "trades": 4,
     "sum_r_net": 2.468,
     "net_inr": 2232.21
    },
    "2020-10": {
     "trades": 3,
     "sum_r_net": 4.591,
     "net_inr": 4476.48
    },
    "2020-11": {
     "trades": 3,
     "sum_r_net": -1.278,
     "net_inr": -1224.94
    },
    "2020-12": {
     "trades": 5,
     "sum_r_net": 5.777,
     "net_inr": 5747.04
    },
    "2021-01": {
     "trades": 3,
     "sum_r_net": 2.037,
     "net_inr": 2049.5
    },
    "2021-02": {
     "trades": 4,
     "sum_r_net": 2.338,
     "net_inr": 2326.71
    },
    "2021-03": {
     "trades": 6,
     "sum_r_net": 45.129,
     "net_inr": 44162.73
    },
    "2021-04": {
     "trades": 5,
     "sum_r_net": 4.367,
     "net_inr": 3861.05
    },
    "2021-05": {
     "trades": 5,
     "sum_r_net": 19.218,
     "net_inr": 18681.76
    },
    "2021-06": {
     "trades": 3,
     "sum_r_net": 1.46,
     "net_inr": 1362.77
    },
    "2021-07": {
     "trades": 5,
     "sum_r_net": 41.59,
     "net_inr": 40912.6
    },
    "2021-08": {
     "trades": 4,
     "sum_r_net": 5.655,
     "net_inr": 5557.15
    },
    "2021-09": {
     "trades": 3,
     "sum_r_net": 23.573,
     "net_inr": 22618.59
    },
    "2021-10": {
     "trades": 8,
     "sum_r_net": 8.227,
     "net_inr": 8158.68
    },
    "2021-11": {
     "trades": 2,
     "sum_r_net": 6.792,
     "net_inr": 6659.49
    },
    "2021-12": {
     "trades": 5,
     "sum_r_net": -4.129,
     "net_inr": -3936.48
    },
    "2022-01": {
     "trades": 5,
     "sum_r_net": 2.262,
     "net_inr": 1812.46
    },
    "2022-02": {
     "trades": 4,
     "sum_r_net": 20.677,
     "net_inr": 16852.71
    },
    "2022-03": {
     "trades": 7,
     "sum_r_net": 0.374,
     "net_inr": 47.09
    },
    "2022-04": {
     "trades": 4,
     "sum_r_net": 5.375,
     "net_inr": 4465.63
    },
    "2022-05": {
     "trades": 4,
     "sum_r_net": 0.458,
     "net_inr": 303.48
    },
    "2022-06": {
     "trades": 5,
     "sum_r_net": 4.28,
     "net_inr": 4263.59
    },
    "2022-07": {
     "trades": 4,
     "sum_r_net": -2.888,
     "net_inr": -2910.79
    },
    "2022-08": {
     "trades": 8,
     "sum_r_net": -1.383,
     "net_inr": -1468.04
    },
    "2022-09": {
     "trades": 7,
     "sum_r_net": 28.568,
     "net_inr": 27312.16
    },
    "2022-10": {
     "trades": 7,
     "sum_r_net": 1.808,
     "net_inr": 1871.08
    },
    "2022-11": {
     "trades": 5,
     "sum_r_net": 1.02,
     "net_inr": 992.72
    },
    "2022-12": {
     "trades": 5,
     "sum_r_net": -2.026,
     "net_inr": -1961.86
    },
    "2023-01": {
     "trades": 5,
     "sum_r_net": 4.363,
     "net_inr": 4099.62
    },
    "2023-02": {
     "trades": 6,
     "sum_r_net": 10.14,
     "net_inr": 10182.62
    },
    "2023-03": {
     "trades": 6,
     "sum_r_net": -8.427,
     "net_inr": -8409.42
    },
    "2023-04": {
     "trades": 5,
     "sum_r_net": -0.746,
     "net_inr": -669.74
    },
    "2023-05": {
     "trades": 4,
     "sum_r_net": 0.725,
     "net_inr": 740.9
    },
    "2023-06": {
     "trades": 6,
     "sum_r_net": 10.764,
     "net_inr": 9685.55
    },
    "2023-07": {
     "trades": 6,
     "sum_r_net": 2.25,
     "net_inr": 2280.08
    },
    "2023-08": {
     "trades": 5,
     "sum_r_net": 12.868,
     "net_inr": 12700.87
    },
    "2023-09": {
     "trades": 8,
     "sum_r_net": 6.396,
     "net_inr": 6097.47
    },
    "2023-10": {
     "trades": 5,
     "sum_r_net": 0.449,
     "net_inr": 429.32
    },
    "2023-11": {
     "trades": 5,
     "sum_r_net": 5.545,
     "net_inr": 5310.73
    },
    "2023-12": {
     "trades": 8,
     "sum_r_net": 29.107,
     "net_inr": 28455.68
    },
    "2024-01": {
     "trades": 3,
     "sum_r_net": 2.407,
     "net_inr": 2393.11
    },
    "2024-02": {
     "trades": 7,
     "sum_r_net": 15.207,
     "net_inr": 15875.86
    },
    "2024-03": {
     "trades": 10,
     "sum_r_net": 11.601,
     "net_inr": 10878.67
    },
    "2024-04": {
     "trades": 5,
     "sum_r_net": 3.17,
     "net_inr": 3158.09
    },
    "2024-05": {
     "trades": 4,
     "sum_r_net": 9.607,
     "net_inr": 9559.86
    },
    "2024-06": {
     "trades": 4,
     "sum_r_net": 0.706,
     "net_inr": 484.84
    },
    "2024-07": {
     "trades": 4,
     "sum_r_net": -1.42,
     "net_inr": -1406.54
    },
    "2024-08": {
     "trades": 5,
     "sum_r_net": 4.458,
     "net_inr": 4452.17
    },
    "2024-09": {
     "trades": 3,
     "sum_r_net": 2.779,
     "net_inr": 3016.51
    },
    "2024-10": {
     "trades": 5,
     "sum_r_net": 1.766,
     "net_inr": 2079.79
    },
    "2024-11": {
     "trades": 7,
     "sum_r_net": 3.466,
     "net_inr": 3646.53
    },
    "2024-12": {
     "trades": 5,
     "sum_r_net": -2.7,
     "net_inr": -2571.08
    },
    "2025-01": {
     "trades": 6,
     "sum_r_net": -2.007,
     "net_inr": -1995.97
    },
    "2025-02": {
     "trades": 8,
     "sum_r_net": -8.3,
     "net_inr": -7577.89
    },
    "2025-03": {
     "trades": 9,
     "sum_r_net": -20.341,
     "net_inr": -18435.56
    },
    "2025-04": {
     "trades": 5,
     "sum_r_net": 0.684,
     "net_inr": 764.41
    },
    "2025-05": {
     "trades": 7,
     "sum_r_net": 6.856,
     "net_inr": 6773.9
    },
    "2025-06": {
     "trades": 8,
     "sum_r_net": 2.358,
     "net_inr": 1995.95
    },
    "2025-07": {
     "trades": 5,
     "sum_r_net": 8.509,
     "net_inr": 7645.3
    },
    "2025-08": {
     "trades": 4,
     "sum_r_net": -1.896,
     "net_inr": -1835.0
    },
    "2025-09": {
     "trades": 7,
     "sum_r_net": 1.912,
     "net_inr": 1126.42
    },
    "2025-10": {
     "trades": 18,
     "sum_r_net": 13.639,
     "net_inr": 13326.71
    }
   }
  }
 },
 "bootstrap": {
  "mean": 1.0262,
  "lower": 0.6456,
  "upper": 1.4431,
  "p_le_0": 0.0,
  "blocks": 63
 },
 "stress_costs": {
  "trades": 347,
  "win_rate": 0.5562,
  "avg_r": 1.0659,
  "avg_r_net": 0.9864,
  "sum_r_net": 342.27,
  "profit_factor": 3.113,
  "max_drawdown_r": 37.08,
  "net_inr": 329731.67,
  "costs_inr": 26050.68,
  "avg_hold_days": 80.1,
  "data_ended": 14,
  "by_year": {
   "2020": {
    "trades": 36,
    "avg_r_net": 3.4975
   },
   "2021": {
    "trades": 53,
    "avg_r_net": 1.8027
   },
   "2022": {
    "trades": 64,
    "avg_r_net": 0.6503
   },
   "2023": {
    "trades": 69,
    "avg_r_net": 0.9298
   },
   "2024": {
    "trades": 61,
    "avg_r_net": 0.1769
   },
   "2025": {
    "trades": 64,
    "avg_r_net": 0.0664
   }
  }
 },
 "stress_slippage": {
  "trades": 347,
  "win_rate": 0.5677,
  "avg_r": 1.0504,
  "avg_r_net": 1.0108,
  "sum_r_net": 350.73,
  "profit_factor": 3.217,
  "max_drawdown_r": 36.33,
  "net_inr": 337138.09,
  "costs_inr": 13019.52,
  "avg_hold_days": 80.1,
  "data_ended": 14,
  "by_year": {
   "2020": {
    "trades": 36,
    "avg_r_net": 3.5208
   },
   "2021": {
    "trades": 53,
    "avg_r_net": 1.8269
   },
   "2022": {
    "trades": 64,
    "avg_r_net": 0.6746
   },
   "2023": {
    "trades": 69,
    "avg_r_net": 0.9541
   },
   "2024": {
    "trades": 61,
    "avg_r_net": 0.2013
   },
   "2025": {
    "trades": 64,
    "avg_r_net": 0.0918
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 347,
  "win_rate": 0.5562,
  "avg_r": 1.0283,
  "avg_r_net": 0.9886,
  "sum_r_net": 343.06,
  "profit_factor": 3.132,
  "max_drawdown_r": 36.86,
  "net_inr": 329711.97,
  "costs_inr": 13004.4,
  "avg_hold_days": 80.1,
  "data_ended": 14,
  "by_year": {
   "2020": {
    "trades": 36,
    "avg_r_net": 3.4938
   },
   "2021": {
    "trades": 53,
    "avg_r_net": 1.8031
   },
   "2022": {
    "trades": 64,
    "avg_r_net": 0.6531
   },
   "2023": {
    "trades": 69,
    "avg_r_net": 0.9321
   },
   "2024": {
    "trades": 61,
    "avg_r_net": 0.1807
   },
   "2025": {
    "trades": 64,
    "avg_r_net": 0.0715
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "base",
   "2022": "base",
   "2023": "top=10",
   "2024": "base",
   "2025": "base"
  },
  "oos": {
   "trades": 297,
   "win_rate": 0.5488,
   "avg_r": 0.7798,
   "avg_r_net": 0.7403,
   "sum_r_net": 219.86,
   "profit_factor": 2.505,
   "max_drawdown_r": 35.96,
   "net_inr": 209654.18,
   "costs_inr": 11051.75,
   "avg_hold_days": 76.1,
   "data_ended": 14,
   "by_year": {
    "2021": {
     "trades": 53,
     "avg_r_net": 1.8433
    },
    "2022": {
     "trades": 64,
     "avg_r_net": 0.6893
    },
    "2023": {
     "trades": 55,
     "avg_r_net": 1.0565
    },
    "2024": {
     "trades": 61,
     "avg_r_net": 0.2157
    },
    "2025": {
     "trades": 64,
     "avg_r_net": 0.106
    }
   }
  },
  "base_by_year": {
   "2021": 1.8433,
   "2022": 0.6893,
   "2023": 0.9695,
   "2024": 0.2157,
   "2025": 0.106
  },
  "eligible_training_trades": {
   "2021": {
    "base": 21,
    "top=10": 12,
    "top=10,weighting=inverse_vol": 12,
    "weighting=inverse_vol": 21,
    "top=20": 28,
    "top=20,weighting=inverse_vol": 28,
    "regime_filter=True,top=10": 8,
    "regime_filter=True,top=10,weighting=inverse_vol": 8,
    "regime_filter=True": 15,
    "regime_filter=True,weighting=inverse_vol": 15,
    "regime_filter=True,top=20": 20,
    "regime_filter=True,top=20,weighting=inverse_vol": 20
   },
   "2022": {
    "base": 74,
    "top=10": 52,
    "top=10,weighting=inverse_vol": 52,
    "weighting=inverse_vol": 74,
    "top=20": 96,
    "top=20,weighting=inverse_vol": 96,
    "regime_filter=True,top=10": 48,
    "regime_filter=True,top=10,weighting=inverse_vol": 48,
    "regime_filter=True": 68,
    "regime_filter=True,weighting=inverse_vol": 68,
    "regime_filter=True,top=20": 88,
    "regime_filter=True,top=20,weighting=inverse_vol": 88
   },
   "2023": {
    "base": 139,
    "top=10": 100,
    "top=10,weighting=inverse_vol": 100,
    "weighting=inverse_vol": 139,
    "top=20": 179,
    "top=20,weighting=inverse_vol": 179,
    "regime_filter=True,top=10": 92,
    "regime_filter=True,top=10,weighting=inverse_vol": 92,
    "regime_filter=True": 133,
    "regime_filter=True,weighting=inverse_vol": 133,
    "regime_filter=True,top=20": 172,
    "regime_filter=True,top=20,weighting=inverse_vol": 172
   },
   "2024": {
    "base": 208,
    "top=10": 155,
    "top=10,weighting=inverse_vol": 155,
    "weighting=inverse_vol": 208,
    "top=20": 262,
    "top=20,weighting=inverse_vol": 262,
    "regime_filter=True,top=10": 149,
    "regime_filter=True,top=10,weighting=inverse_vol": 149,
    "regime_filter=True": 208,
    "regime_filter=True,weighting=inverse_vol": 208,
    "regime_filter=True,top=20": 262,
    "regime_filter=True,top=20,weighting=inverse_vol": 262
   },
   "2025": {
    "base": 270,
    "top=10": 197,
    "top=10,weighting=inverse_vol": 197,
    "weighting=inverse_vol": 270,
    "top=20": 342,
    "top=20,weighting=inverse_vol": 342,
    "regime_filter=True,top=10": 191,
    "regime_filter=True,top=10,weighting=inverse_vol": 191,
    "regime_filter=True": 270,
    "regime_filter=True,weighting=inverse_vol": 270,
    "regime_filter=True,top=20": 342,
    "regime_filter=True,top=20,weighting=inverse_vol": 342
   }
  }
 },
 "sensitivity": {
  "base": 1.0262,
  "top=10": 0.9996,
  "top=10,weighting=inverse_vol": 0.9996,
  "weighting=inverse_vol": 1.0262,
  "top=20": 1.0194,
  "top=20,weighting=inverse_vol": 1.0194,
  "regime_filter=True,top=10": 0.9224,
  "regime_filter=True,top=10,weighting=inverse_vol": 0.9224,
  "regime_filter=True": 0.9367,
  "regime_filter=True,weighting=inverse_vol": 0.9367,
  "regime_filter=True,top=20": 0.8987,
  "regime_filter=True,top=20,weighting=inverse_vol": 0.8987
 },
 "pbo": {
  "pbo": 0.8,
  "splits": 252,
  "median_logit": -0.9985,
  "single": 0.8135,
  "distribution": {
   "median": 0.8,
   "share_le_030": 0.009,
   "min": 0.2976,
   "max": 0.9841,
   "n": 117
  },
  "rule": "median over the evaluation set"
 },
 "halves": {
  "top100": 0.7623,
  "next100": 1.2068
 },
 "top5_symbols": [
  "DIXON",
  "RAMASTEEL",
  "TATAELXSI",
  "ADANIGREEN",
  "MAZDOCK"
 ],
 "suspect_windows": {
  "trades_dropped": 3,
  "their_avg_r_net": 0.9461,
  "avg_r_net_if_kept": 1.0255
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 12 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
