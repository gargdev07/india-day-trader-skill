# rs_momentum@1: revision_validation stage

Experiment E00465, 2026-12-12. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | -0.0101 | **no** |
| costs x2.0 | avg net R > 0 | 0.0557 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.0772 | yes |
| walk-forward out of sample | avg net R > 0 | 0.1493 | yes |
| positive years (base rules) | >= 3 of 5 | 2 | **no** |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.246 | yes |
| both universe halves | avg net R > 0 | {'top100': 0.0954, 'next100': 0.0819} | yes |
| without the 5 best stocks | avg net R > 0 | 0.0212 | yes |

```json
{
 "base": {
  "trades": 511,
  "win_rate": 0.4795,
  "avg_r": 0.1204,
  "avg_r_net": 0.088,
  "sum_r_net": 44.98,
  "profit_factor": 1.244,
  "max_drawdown_r": 21.9,
  "net_inr": 44995.13,
  "costs_inr": 15662.72,
  "avg_hold_days": 25.4,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.2229
   },
   "2021": {
    "trades": 120,
    "avg_r_net": 0.1331
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.0071
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.2801
   },
   "2024": {
    "trades": 119,
    "avg_r_net": -0.0681
   },
   "2025": {
    "trades": 43,
    "avg_r_net": -0.1011
   }
  },
  "performance": {
   "trades": 511,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 0.643,
   "sortino": 1.135,
   "recovery_factor": 2.054,
   "worst_trade_r": -1.3796,
   "tail_loss_5pct_r": -1.096,
   "worst_month_r": -10.161,
   "round_trips_per_year": 95.8,
   "turnover_inr_per_year": 1342138.0,
   "cost_to_gross_profit": 0.0688,
   "cost_to_total_gross": 0.2582,
   "exposure": 0.8096,
   "avg_open_positions": 6.917,
   "max_consecutive_losses": 13,
   "positive_months": 0.4531,
   "monthly": {
    "2020-07": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2020-08": {
     "trades": 1,
     "sum_r_net": -1.033,
     "net_inr": -1014.22
    },
    "2020-09": {
     "trades": 9,
     "sum_r_net": 4.07,
     "net_inr": 3976.47
    },
    "2020-10": {
     "trades": 13,
     "sum_r_net": 3.342,
     "net_inr": 3274.83
    },
    "2020-11": {
     "trades": 9,
     "sum_r_net": -1.57,
     "net_inr": -1559.23
    },
    "2020-12": {
     "trades": 11,
     "sum_r_net": 4.42,
     "net_inr": 4172.91
    },
    "2021-01": {
     "trades": 9,
     "sum_r_net": -0.149,
     "net_inr": -189.54
    },
    "2021-02": {
     "trades": 8,
     "sum_r_net": -0.983,
     "net_inr": -1002.98
    },
    "2021-03": {
     "trades": 12,
     "sum_r_net": 8.264,
     "net_inr": 8344.93
    },
    "2021-04": {
     "trades": 8,
     "sum_r_net": 0.733,
     "net_inr": 578.21
    },
    "2021-05": {
     "trades": 11,
     "sum_r_net": 6.38,
     "net_inr": 6127.95
    },
    "2021-06": {
     "trades": 12,
     "sum_r_net": 3.112,
     "net_inr": 3144.86
    },
    "2021-07": {
     "trades": 9,
     "sum_r_net": 0.032,
     "net_inr": 51.76
    },
    "2021-08": {
     "trades": 11,
     "sum_r_net": 5.612,
     "net_inr": 5447.2
    },
    "2021-09": {
     "trades": 9,
     "sum_r_net": -3.262,
     "net_inr": -2827.78
    },
    "2021-10": {
     "trades": 12,
     "sum_r_net": -0.224,
     "net_inr": -195.63
    },
    "2021-11": {
     "trades": 8,
     "sum_r_net": 0.244,
     "net_inr": 73.14
    },
    "2021-12": {
     "trades": 10,
     "sum_r_net": -4.306,
     "net_inr": -3991.98
    },
    "2022-01": {
     "trades": 11,
     "sum_r_net": -0.668,
     "net_inr": -649.83
    },
    "2022-02": {
     "trades": 13,
     "sum_r_net": -4.865,
     "net_inr": -4607.07
    },
    "2022-03": {
     "trades": 4,
     "sum_r_net": -0.78,
     "net_inr": -715.98
    },
    "2022-04": {
     "trades": 3,
     "sum_r_net": -3.101,
     "net_inr": -3041.09
    },
    "2022-05": {
     "trades": 6,
     "sum_r_net": 4.414,
     "net_inr": 4199.22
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
     "sum_r_net": -2.084,
     "net_inr": -1809.4
    },
    "2022-09": {
     "trades": 11,
     "sum_r_net": 4.253,
     "net_inr": 3750.77
    },
    "2022-10": {
     "trades": 7,
     "sum_r_net": 1.776,
     "net_inr": 1706.61
    },
    "2022-11": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2022-12": {
     "trades": 17,
     "sum_r_net": 1.128,
     "net_inr": 1227.97
    },
    "2023-01": {
     "trades": 5,
     "sum_r_net": -0.192,
     "net_inr": -170.01
    },
    "2023-02": {
     "trades": 13,
     "sum_r_net": -5.148,
     "net_inr": -5076.38
    },
    "2023-03": {
     "trades": 7,
     "sum_r_net": -1.084,
     "net_inr": -1025.41
    },
    "2023-04": {
     "trades": 8,
     "sum_r_net": 1.501,
     "net_inr": 1334.28
    },
    "2023-05": {
     "trades": 2,
     "sum_r_net": -2.088,
     "net_inr": -2025.86
    },
    "2023-06": {
     "trades": 8,
     "sum_r_net": 8.975,
     "net_inr": 8762.79
    },
    "2023-07": {
     "trades": 10,
     "sum_r_net": 3.332,
     "net_inr": 3189.57
    },
    "2023-08": {
     "trades": 13,
     "sum_r_net": 6.011,
     "net_inr": 5667.77
    },
    "2023-09": {
     "trades": 9,
     "sum_r_net": -0.713,
     "net_inr": -747.2
    },
    "2023-10": {
     "trades": 9,
     "sum_r_net": 5.973,
     "net_inr": 5912.56
    },
    "2023-11": {
     "trades": 9,
     "sum_r_net": 0.844,
     "net_inr": 843.93
    },
    "2023-12": {
     "trades": 10,
     "sum_r_net": 10.235,
     "net_inr": 9773.62
    },
    "2024-01": {
     "trades": 12,
     "sum_r_net": 2.961,
     "net_inr": 3070.16
    },
    "2024-02": {
     "trades": 14,
     "sum_r_net": 0.426,
     "net_inr": 315.44
    },
    "2024-03": {
     "trades": 14,
     "sum_r_net": -10.161,
     "net_inr": -9919.53
    },
    "2024-04": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2024-05": {
     "trades": 13,
     "sum_r_net": 3.084,
     "net_inr": 3029.21
    },
    "2024-06": {
     "trades": 13,
     "sum_r_net": -0.214,
     "net_inr": 406.3
    },
    "2024-07": {
     "trades": 8,
     "sum_r_net": -4.758,
     "net_inr": -4247.27
    },
    "2024-08": {
     "trades": 9,
     "sum_r_net": -2.912,
     "net_inr": -2869.82
    },
    "2024-09": {
     "trades": 8,
     "sum_r_net": -0.637,
     "net_inr": -503.68
    },
    "2024-10": {
     "trades": 13,
     "sum_r_net": 2.96,
     "net_inr": 2837.18
    },
    "2024-11": {
     "trades": 8,
     "sum_r_net": -2.312,
     "net_inr": -2415.82
    },
    "2024-12": {
     "trades": 8,
     "sum_r_net": -0.479,
     "net_inr": -410.43
    },
    "2025-01": {
     "trades": 9,
     "sum_r_net": 8.972,
     "net_inr": 7777.79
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
     "sum_r_net": -2.087,
     "net_inr": -2018.52
    },
    "2025-06": {
     "trades": 7,
     "sum_r_net": 4.065,
     "net_inr": 3761.7
    },
    "2025-07": {
     "trades": 13,
     "sum_r_net": -5.758,
     "net_inr": -4853.6
    },
    "2025-08": {
     "trades": 4,
     "sum_r_net": -3.411,
     "net_inr": -2871.99
    },
    "2025-09": {
     "trades": 7,
     "sum_r_net": 1.12,
     "net_inr": 1129.01
    },
    "2025-10": {
     "trades": 10,
     "sum_r_net": 1.723,
     "net_inr": 1867.24
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.088,
  "lower": -0.0101,
  "upper": 0.1821,
  "p_le_0": 0.0694,
  "blocks": 56
 },
 "stress_costs": {
  "trades": 511,
  "win_rate": 0.4736,
  "avg_r": 0.1204,
  "avg_r_net": 0.0557,
  "sum_r_net": 28.46,
  "profit_factor": 1.148,
  "max_drawdown_r": 24.73,
  "net_inr": 29332.41,
  "costs_inr": 31325.44,
  "avg_hold_days": 25.4,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.1916
   },
   "2021": {
    "trades": 120,
    "avg_r_net": 0.1017
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.0407
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.247
   },
   "2024": {
    "trades": 119,
    "avg_r_net": -0.0987
   },
   "2025": {
    "trades": 43,
    "avg_r_net": -0.1383
   }
  }
 },
 "stress_slippage": {
  "trades": 511,
  "win_rate": 0.4775,
  "avg_r": 0.1095,
  "avg_r_net": 0.0772,
  "sum_r_net": 39.44,
  "profit_factor": 1.212,
  "max_drawdown_r": 22.59,
  "net_inr": 40298.16,
  "costs_inr": 15612.09,
  "avg_hold_days": 25.4,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.2125
   },
   "2021": {
    "trades": 120,
    "avg_r_net": 0.123
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.0187
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.2675
   },
   "2024": {
    "trades": 119,
    "avg_r_net": -0.0778
   },
   "2025": {
    "trades": 43,
    "avg_r_net": -0.1123
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 511,
  "win_rate": 0.4755,
  "avg_r": 0.0941,
  "avg_r_net": 0.0619,
  "sum_r_net": 31.62,
  "profit_factor": 1.168,
  "max_drawdown_r": 23.79,
  "net_inr": 33644.4,
  "costs_inr": 15536.01,
  "avg_hold_days": 25.4,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.1971
   },
   "2021": {
    "trades": 120,
    "avg_r_net": 0.1089
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.0348
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.2497
   },
   "2024": {
    "trades": 119,
    "avg_r_net": -0.0912
   },
   "2025": {
    "trades": 43,
    "avg_r_net": -0.1283
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "lookback=126",
   "2022": "lookback=126,top=15",
   "2023": "lookback=126",
   "2024": "lookback=126,top=5",
   "2025": "lookback=126,top=5"
  },
  "oos": {
   "trades": 411,
   "win_rate": 0.4793,
   "avg_r": 0.1829,
   "avg_r_net": 0.1493,
   "sum_r_net": 61.37,
   "profit_factor": 1.408,
   "max_drawdown_r": 33.86,
   "net_inr": 60470.31,
   "costs_inr": 13022.9,
   "avg_hold_days": 25.5,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 120,
     "avg_r_net": 0.1489
    },
    "2022": {
     "trades": 103,
     "avg_r_net": -0.0859
    },
    "2023": {
     "trades": 110,
     "avg_r_net": 0.2821
    },
    "2024": {
     "trades": 59,
     "avg_r_net": 0.2433
    },
    "2025": {
     "trades": 19,
     "avg_r_net": 0.3667
    }
   }
  },
  "base_by_year": {
   "2021": 0.1331,
   "2022": -0.0071,
   "2023": 0.2801,
   "2024": -0.0681,
   "2025": -0.1011
  },
  "eligible_training_trades": {
   "2021": {
    "base": 43,
    "lookback=42,top=5": 20,
    "lookback=42": 41,
    "lookback=42,top=15": 62,
    "top=5": 22,
    "top=15": 64,
    "lookback=126,top=5": 21,
    "lookback=126": 42,
    "lookback=126,top=15": 62
   },
   "2022": {
    "base": 162,
    "lookback=42,top=5": 82,
    "lookback=42": 162,
    "lookback=42,top=15": 244,
    "top=5": 81,
    "top=15": 241,
    "lookback=126,top=5": 81,
    "lookback=126": 163,
    "lookback=126,top=15": 243
   },
   "2023": {
    "base": 236,
    "lookback=42,top=5": 118,
    "lookback=42": 235,
    "lookback=42,top=15": 350,
    "top=5": 119,
    "top=15": 350,
    "lookback=126,top=5": 119,
    "lookback=126": 236,
    "lookback=126,top=15": 352
   },
   "2024": {
    "base": 339,
    "lookback=42,top=5": 169,
    "lookback=42": 337,
    "lookback=42,top=15": 506,
    "top=5": 170,
    "top=15": 506,
    "lookback=126,top=5": 170,
    "lookback=126": 339,
    "lookback=126,top=15": 509
   },
   "2025": {
    "base": 459,
    "lookback=42,top=5": 228,
    "lookback=42": 455,
    "lookback=42,top=15": 682,
    "top=5": 229,
    "top=15": 685,
    "lookback=126,top=5": 230,
    "lookback=126": 454,
    "lookback=126,top=15": 683
   }
  }
 },
 "sensitivity": {
  "base": 0.088,
  "lookback=42,top=5": 0.1529,
  "lookback=42": 0.068,
  "lookback=42,top=15": 0.1123,
  "top=5": 0.1416,
  "top=15": 0.1211,
  "lookback=126,top=5": 0.2201,
  "lookback=126": 0.1798,
  "lookback=126,top=15": 0.1914
 },
 "pbo": {
  "pbo": 0.246,
  "splits": 252,
  "median_logit": 0.8473
 },
 "halves": {
  "top100": 0.0954,
  "next100": 0.0819
 },
 "top5_symbols": [
  "BSE",
  "JINDALSAW",
  "ADANIGREEN",
  "MAZDOCK",
  "GRAPHITE"
 ],
 "suspect_windows": {
  "trades_dropped": 0,
  "their_avg_r_net": null,
  "avg_r_net_if_kept": 0.088
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
