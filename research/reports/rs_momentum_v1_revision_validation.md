# rs_momentum@1: revision_validation stage

Experiment E00130, 2026-11-06. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0366 | yes |
| costs x2.0 | avg net R > 0 | 0.1155 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.1368 | yes |
| walk-forward out of sample | avg net R > 0 | 0.171 | yes |
| positive years (base rules) | >= 3 of 5 | 3 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.373 | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.1504, 'next100': 0.1457} | yes |
| without the 5 best stocks | avg net R > 0 | 0.0786 | yes |

```json
{
 "base": {
  "trades": 510,
  "win_rate": 0.4882,
  "avg_r": 0.1802,
  "avg_r_net": 0.1478,
  "sum_r_net": 75.4,
  "profit_factor": 1.414,
  "max_drawdown_r": 16.45,
  "net_inr": 74684.34,
  "costs_inr": 15642.85,
  "avg_hold_days": 29.2,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.2356
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.2438
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.0
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.2582
   },
   "2024": {
    "trades": 119,
    "avg_r_net": 0.1031
   },
   "2025": {
    "trades": 43,
    "avg_r_net": -0.141
   }
  },
  "performance": {
   "trades": 510,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 0.924,
   "sortino": 1.918,
   "recovery_factor": 4.583,
   "worst_trade_r": -1.6418,
   "tail_loss_5pct_r": -1.1161,
   "worst_month_r": -10.161,
   "round_trips_per_year": 95.6,
   "turnover_inr_per_year": 1341761.0,
   "cost_to_gross_profit": 0.0612,
   "cost_to_total_gross": 0.1732,
   "exposure": 0.8917,
   "avg_open_positions": 7.896,
   "max_consecutive_losses": 13,
   "positive_months": 0.4844,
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
     "sum_r_net": 4.126,
     "net_inr": 4056.7
    },
    "2020-11": {
     "trades": 9,
     "sum_r_net": -1.173,
     "net_inr": -1191.01
    },
    "2020-12": {
     "trades": 11,
     "sum_r_net": 3.873,
     "net_inr": 3676.29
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
     "sum_r_net": 8.762,
     "net_inr": 8840.91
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
     "trades": 10,
     "sum_r_net": 5.491,
     "net_inr": 5279.46
    },
    "2021-07": {
     "trades": 7,
     "sum_r_net": -1.82,
     "net_inr": -1767.79
    },
    "2021-08": {
     "trades": 9,
     "sum_r_net": 2.384,
     "net_inr": 2280.19
    },
    "2021-09": {
     "trades": 13,
     "sum_r_net": 1.159,
     "net_inr": 1454.48
    },
    "2021-10": {
     "trades": 11,
     "sum_r_net": 1.748,
     "net_inr": 1749.52
    },
    "2021-11": {
     "trades": 6,
     "sum_r_net": 1.298,
     "net_inr": 1116.61
    },
    "2021-12": {
     "trades": 13,
     "sum_r_net": -5.205,
     "net_inr": -4861.49
    },
    "2022-01": {
     "trades": 10,
     "sum_r_net": 3.482,
     "net_inr": 3457.17
    },
    "2022-02": {
     "trades": 14,
     "sum_r_net": -5.277,
     "net_inr": -5057.44
    },
    "2022-03": {
     "trades": 3,
     "sum_r_net": -0.478,
     "net_inr": -414.35
    },
    "2022-04": {
     "trades": 4,
     "sum_r_net": 3.449,
     "net_inr": 3332.42
    },
    "2022-05": {
     "trades": 7,
     "sum_r_net": 1.55,
     "net_inr": 1460.1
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
     "trades": 6,
     "sum_r_net": 1.611,
     "net_inr": 1513.17
    },
    "2022-11": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2022-12": {
     "trades": 18,
     "sum_r_net": 2.753,
     "net_inr": 2852.76
    },
    "2023-01": {
     "trades": 6,
     "sum_r_net": -1.224,
     "net_inr": -1201.98
    },
    "2023-02": {
     "trades": 12,
     "sum_r_net": -5.292,
     "net_inr": -5214.26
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
     "trades": 8,
     "sum_r_net": -1.287,
     "net_inr": -1297.98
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
     "trades": 11,
     "sum_r_net": 9.583,
     "net_inr": 9147.71
    },
    "2024-01": {
     "trades": 12,
     "sum_r_net": 2.961,
     "net_inr": 3070.16
    },
    "2024-02": {
     "trades": 13,
     "sum_r_net": -0.504,
     "net_inr": -601.78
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
     "trades": 11,
     "sum_r_net": 1.142,
     "net_inr": 1092.12
    },
    "2024-06": {
     "trades": 14,
     "sum_r_net": 4.132,
     "net_inr": 4724.0
    },
    "2024-07": {
     "trades": 7,
     "sum_r_net": -3.722,
     "net_inr": -3371.06
    },
    "2024-08": {
     "trades": 10,
     "sum_r_net": -0.057,
     "net_inr": -20.2
    },
    "2024-09": {
     "trades": 8,
     "sum_r_net": -0.637,
     "net_inr": -503.68
    },
    "2024-10": {
     "trades": 12,
     "sum_r_net": 11.259,
     "net_inr": 11119.49
    },
    "2024-11": {
     "trades": 7,
     "sum_r_net": -2.076,
     "net_inr": -2179.58
    },
    "2024-12": {
     "trades": 11,
     "sum_r_net": -2.047,
     "net_inr": -1970.06
    },
    "2025-01": {
     "trades": 9,
     "sum_r_net": 18.173,
     "net_inr": 16802.8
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
     "trades": 2,
     "sum_r_net": -2.087,
     "net_inr": -2018.52
    },
    "2025-06": {
     "trades": 7,
     "sum_r_net": 4.405,
     "net_inr": 4145.16
    },
    "2025-07": {
     "trades": 12,
     "sum_r_net": -6.571,
     "net_inr": -5664.69
    },
    "2025-08": {
     "trades": 4,
     "sum_r_net": -3.411,
     "net_inr": -2871.99
    },
    "2025-09": {
     "trades": 8,
     "sum_r_net": -0.123,
     "net_inr": -159.28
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
  "mean": 0.1478,
  "lower": 0.0366,
  "upper": 0.2571,
  "p_le_0": 0.0164,
  "blocks": 57
 },
 "stress_costs": {
  "trades": 510,
  "win_rate": 0.4824,
  "avg_r": 0.1802,
  "avg_r_net": 0.1155,
  "sum_r_net": 58.91,
  "profit_factor": 1.31,
  "max_drawdown_r": 17.7,
  "net_inr": 59041.49,
  "costs_inr": 31285.7,
  "avg_hold_days": 29.2,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.2042
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.2124
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.0334
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.2252
   },
   "2024": {
    "trades": 119,
    "avg_r_net": 0.0723
   },
   "2025": {
    "trades": 43,
    "avg_r_net": -0.178
   }
  }
 },
 "stress_slippage": {
  "trades": 510,
  "win_rate": 0.4863,
  "avg_r": 0.169,
  "avg_r_net": 0.1368,
  "sum_r_net": 69.75,
  "profit_factor": 1.38,
  "max_drawdown_r": 16.55,
  "net_inr": 69909.55,
  "costs_inr": 15593.9,
  "avg_hold_days": 29.2,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.2253
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.2332
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.0113
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.2458
   },
   "2024": {
    "trades": 119,
    "avg_r_net": 0.0925
   },
   "2025": {
    "trades": 43,
    "avg_r_net": -0.1519
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 510,
  "win_rate": 0.4843,
  "avg_r": 0.1532,
  "avg_r_net": 0.1211,
  "sum_r_net": 61.78,
  "profit_factor": 1.332,
  "max_drawdown_r": 17.14,
  "net_inr": 63050.65,
  "costs_inr": 15518.68,
  "avg_hold_days": 29.2,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.2103
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.2184
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.0272
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.2282
   },
   "2024": {
    "trades": 119,
    "avg_r_net": 0.0777
   },
   "2025": {
    "trades": 43,
    "avg_r_net": -0.1674
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "lookback=126",
   "2022": "lookback=126,top=15",
   "2023": "lookback=42,top=5",
   "2024": "lookback=126,top=5",
   "2025": "lookback=126,top=5"
  },
  "oos": {
   "trades": 357,
   "win_rate": 0.4706,
   "avg_r": 0.204,
   "avg_r_net": 0.171,
   "sum_r_net": 61.04,
   "profit_factor": 1.452,
   "max_drawdown_r": 22.13,
   "net_inr": 59704.84,
   "costs_inr": 11086.96,
   "avg_hold_days": 31.0,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 119,
     "avg_r_net": 0.2559
    },
    "2022": {
     "trades": 104,
     "avg_r_net": -0.1013
    },
    "2023": {
     "trades": 55,
     "avg_r_net": 0.2826
    },
    "2024": {
     "trades": 59,
     "avg_r_net": 0.365
    },
    "2025": {
     "trades": 20,
     "avg_r_net": 0.2023
    }
   }
  },
  "base_by_year": {
   "2021": 0.2438,
   "2022": -0.0,
   "2023": 0.2582,
   "2024": 0.1031,
   "2025": -0.141
  }
 },
 "sensitivity": {
  "base": 0.1478,
  "lookback=42,top=5": 0.2021,
  "lookback=42": 0.1054,
  "lookback=42,top=15": 0.1348,
  "top=5": 0.2377,
  "top=15": 0.1604,
  "lookback=126,top=5": 0.2761,
  "lookback=126": 0.2148,
  "lookback=126,top=15": 0.2176
 },
 "pbo": {
  "pbo": 0.373,
  "splits": 252,
  "median_logit": 0.8473
 },
 "halves": {
  "top100": 0.1504,
  "next100": 0.1457
 },
 "top5_symbols": [
  "SKYGOLD",
  "BSE",
  "JINDALSAW",
  "MAZDOCK",
  "GRAPHITE"
 ],
 "suspect_windows": {
  "trades_dropped": 1,
  "their_avg_r_net": -2.9385,
  "avg_r_net_if_kept": 0.1418
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
