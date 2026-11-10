# sector_momentum@1: revision_validation stage

Experiment E00256, 2026-11-11. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | -0.0363 | **no** |
| costs x2.0 | avg net R > 0 | 0.0671 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.0896 | yes |
| walk-forward out of sample | avg net R > 0 | 0.0702 | yes |
| positive years (base rules) | >= 3 of 5 | 3 | yes |
| parameter neighbours positive | >= 70 % | 89 % | yes |
| PBO (CSCV) | <= 0.3 | 0.5754 | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.1699, 'next100': 0.0375} | yes |
| without the 5 best stocks | avg net R > 0 | -0.0061 | **no** |

```json
{
 "base": {
  "trades": 269,
  "win_rate": 0.4647,
  "avg_r": 0.1378,
  "avg_r_net": 0.1025,
  "sum_r_net": 27.56,
  "profit_factor": 1.261,
  "max_drawdown_r": 15.98,
  "net_inr": 26022.78,
  "costs_inr": 8957.31,
  "avg_hold_days": 24.9,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 25,
    "avg_r_net": 0.383
   },
   "2021": {
    "trades": 62,
    "avg_r_net": 0.2723
   },
   "2022": {
    "trades": 40,
    "avg_r_net": 0.1095
   },
   "2023": {
    "trades": 60,
    "avg_r_net": 0.133
   },
   "2024": {
    "trades": 61,
    "avg_r_net": -0.115
   },
   "2025": {
    "trades": 21,
    "avg_r_net": -0.2019
   }
  },
  "performance": {
   "trades": 269,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 0.514,
   "sortino": 1.047,
   "recovery_factor": 1.725,
   "worst_trade_r": -1.1998,
   "tail_loss_5pct_r": -1.0651,
   "worst_month_r": -5.176,
   "round_trips_per_year": 50.4,
   "turnover_inr_per_year": 823354.0,
   "cost_to_gross_profit": 0.0688,
   "cost_to_total_gross": 0.2561,
   "exposure": 0.8014,
   "avg_open_positions": 3.571,
   "max_consecutive_losses": 11,
   "positive_months": 0.4375,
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
     "trades": 5,
     "sum_r_net": 1.477,
     "net_inr": 1496.19
    },
    "2020-10": {
     "trades": 4,
     "sum_r_net": -2.533,
     "net_inr": -2497.47
    },
    "2020-11": {
     "trades": 4,
     "sum_r_net": 0.321,
     "net_inr": 355.13
    },
    "2020-12": {
     "trades": 8,
     "sum_r_net": 9.056,
     "net_inr": 9056.5
    },
    "2021-01": {
     "trades": 6,
     "sum_r_net": -0.81,
     "net_inr": -832.36
    },
    "2021-02": {
     "trades": 4,
     "sum_r_net": 0.054,
     "net_inr": 38.08
    },
    "2021-03": {
     "trades": 6,
     "sum_r_net": 8.344,
     "net_inr": 8083.34
    },
    "2021-04": {
     "trades": 4,
     "sum_r_net": 0.484,
     "net_inr": 433.73
    },
    "2021-05": {
     "trades": 6,
     "sum_r_net": 4.877,
     "net_inr": 4852.88
    },
    "2021-06": {
     "trades": 6,
     "sum_r_net": -2.278,
     "net_inr": -2016.67
    },
    "2021-07": {
     "trades": 4,
     "sum_r_net": 4.698,
     "net_inr": 4660.46
    },
    "2021-08": {
     "trades": 8,
     "sum_r_net": 1.493,
     "net_inr": 1551.77
    },
    "2021-09": {
     "trades": 2,
     "sum_r_net": -0.741,
     "net_inr": -737.42
    },
    "2021-10": {
     "trades": 8,
     "sum_r_net": 4.727,
     "net_inr": 4141.33
    },
    "2021-11": {
     "trades": 4,
     "sum_r_net": 0.121,
     "net_inr": -31.82
    },
    "2021-12": {
     "trades": 7,
     "sum_r_net": -2.413,
     "net_inr": -2073.15
    },
    "2022-01": {
     "trades": 3,
     "sum_r_net": -2.493,
     "net_inr": -2441.99
    },
    "2022-02": {
     "trades": 7,
     "sum_r_net": -2.907,
     "net_inr": -2633.18
    },
    "2022-03": {
     "trades": 1,
     "sum_r_net": -0.43,
     "net_inr": -370.81
    },
    "2022-04": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2022-05": {
     "trades": 6,
     "sum_r_net": 6.971,
     "net_inr": 6591.67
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
     "trades": 11,
     "sum_r_net": 0.317,
     "net_inr": -104.53
    },
    "2022-10": {
     "trades": 1,
     "sum_r_net": -0.308,
     "net_inr": -307.82
    },
    "2022-11": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2022-12": {
     "trades": 10,
     "sum_r_net": 2.497,
     "net_inr": 2554.69
    },
    "2023-01": {
     "trades": 4,
     "sum_r_net": -1.743,
     "net_inr": -1708.87
    },
    "2023-02": {
     "trades": 7,
     "sum_r_net": -2.882,
     "net_inr": -2827.61
    },
    "2023-03": {
     "trades": 5,
     "sum_r_net": -3.762,
     "net_inr": -3640.05
    },
    "2023-04": {
     "trades": 3,
     "sum_r_net": -0.313,
     "net_inr": -350.19
    },
    "2023-05": {
     "trades": 3,
     "sum_r_net": -3.147,
     "net_inr": -3023.87
    },
    "2023-06": {
     "trades": 3,
     "sum_r_net": 7.199,
     "net_inr": 6983.55
    },
    "2023-07": {
     "trades": 5,
     "sum_r_net": -0.334,
     "net_inr": -302.67
    },
    "2023-08": {
     "trades": 8,
     "sum_r_net": 5.788,
     "net_inr": 5857.42
    },
    "2023-09": {
     "trades": 5,
     "sum_r_net": -0.629,
     "net_inr": -638.05
    },
    "2023-10": {
     "trades": 7,
     "sum_r_net": 0.969,
     "net_inr": 1000.52
    },
    "2023-11": {
     "trades": 3,
     "sum_r_net": 0.018,
     "net_inr": 34.26
    },
    "2023-12": {
     "trades": 4,
     "sum_r_net": 2.725,
     "net_inr": 2647.78
    },
    "2024-01": {
     "trades": 6,
     "sum_r_net": 3.376,
     "net_inr": 3301.27
    },
    "2024-02": {
     "trades": 7,
     "sum_r_net": 0.805,
     "net_inr": 735.54
    },
    "2024-03": {
     "trades": 9,
     "sum_r_net": -5.176,
     "net_inr": -5095.05
    },
    "2024-04": {
     "trades": 1,
     "sum_r_net": 0.033,
     "net_inr": 32.88
    },
    "2024-05": {
     "trades": 4,
     "sum_r_net": 0.114,
     "net_inr": 96.05
    },
    "2024-06": {
     "trades": 8,
     "sum_r_net": 4.591,
     "net_inr": 2941.26
    },
    "2024-07": {
     "trades": 4,
     "sum_r_net": -0.623,
     "net_inr": -642.83
    },
    "2024-08": {
     "trades": 7,
     "sum_r_net": 0.124,
     "net_inr": 118.83
    },
    "2024-09": {
     "trades": 4,
     "sum_r_net": -0.832,
     "net_inr": -784.54
    },
    "2024-10": {
     "trades": 8,
     "sum_r_net": -4.083,
     "net_inr": -3604.06
    },
    "2024-11": {
     "trades": 2,
     "sum_r_net": -1.11,
     "net_inr": -1092.69
    },
    "2024-12": {
     "trades": 4,
     "sum_r_net": -1.722,
     "net_inr": -1794.08
    },
    "2025-01": {
     "trades": 2,
     "sum_r_net": 1.892,
     "net_inr": 1584.76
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
     "trades": 4,
     "sum_r_net": 0.307,
     "net_inr": 275.84
    },
    "2025-07": {
     "trades": 7,
     "sum_r_net": -2.589,
     "net_inr": -2227.02
    },
    "2025-08": {
     "trades": 1,
     "sum_r_net": -0.692,
     "net_inr": -400.31
    },
    "2025-09": {
     "trades": 5,
     "sum_r_net": -0.408,
     "net_inr": -418.69
    },
    "2025-10": {
     "trades": 2,
     "sum_r_net": 1.228,
     "net_inr": 1213.37
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.1025,
  "lower": -0.0363,
  "upper": 0.2402,
  "p_le_0": 0.1162,
  "blocks": 54
 },
 "stress_costs": {
  "trades": 269,
  "win_rate": 0.4498,
  "avg_r": 0.1378,
  "avg_r_net": 0.0671,
  "sum_r_net": 18.06,
  "profit_factor": 1.164,
  "max_drawdown_r": 17.37,
  "net_inr": 17065.47,
  "costs_inr": 17914.62,
  "avg_hold_days": 24.9,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 25,
    "avg_r_net": 0.3475
   },
   "2021": {
    "trades": 62,
    "avg_r_net": 0.2386
   },
   "2022": {
    "trades": 40,
    "avg_r_net": 0.0724
   },
   "2023": {
    "trades": 60,
    "avg_r_net": 0.0961
   },
   "2024": {
    "trades": 61,
    "avg_r_net": -0.1485
   },
   "2025": {
    "trades": 21,
    "avg_r_net": -0.2394
   }
  }
 },
 "stress_slippage": {
  "trades": 269,
  "win_rate": 0.4572,
  "avg_r": 0.1248,
  "avg_r_net": 0.0896,
  "sum_r_net": 24.1,
  "profit_factor": 1.226,
  "max_drawdown_r": 16.22,
  "net_inr": 23267.62,
  "costs_inr": 8916.29,
  "avg_hold_days": 24.9,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 25,
    "avg_r_net": 0.3682
   },
   "2021": {
    "trades": 62,
    "avg_r_net": 0.2598
   },
   "2022": {
    "trades": 40,
    "avg_r_net": 0.0949
   },
   "2023": {
    "trades": 60,
    "avg_r_net": 0.1186
   },
   "2024": {
    "trades": 61,
    "avg_r_net": -0.1258
   },
   "2025": {
    "trades": 21,
    "avg_r_net": -0.2123
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 269,
  "win_rate": 0.4498,
  "avg_r": 0.1065,
  "avg_r_net": 0.0714,
  "sum_r_net": 19.2,
  "profit_factor": 1.178,
  "max_drawdown_r": 16.75,
  "net_inr": 19138.6,
  "costs_inr": 8858.45,
  "avg_hold_days": 24.9,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 25,
    "avg_r_net": 0.3467
   },
   "2021": {
    "trades": 62,
    "avg_r_net": 0.2421
   },
   "2022": {
    "trades": 40,
    "avg_r_net": 0.075
   },
   "2023": {
    "trades": 60,
    "avg_r_net": 0.0983
   },
   "2024": {
    "trades": 61,
    "avg_r_net": -0.1409
   },
   "2025": {
    "trades": 21,
    "avg_r_net": -0.2277
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "lookback=126,top_industries=3",
   "2022": "lookback=126,top_industries=3",
   "2023": "base",
   "2024": "lookback=126,top_industries=3",
   "2025": "lookback=126"
  },
  "oos": {
   "trades": 324,
   "win_rate": 0.4537,
   "avg_r": 0.1059,
   "avg_r_net": 0.0702,
   "sum_r_net": 22.74,
   "profit_factor": 1.163,
   "max_drawdown_r": 26.95,
   "net_inr": 22996.93,
   "costs_inr": 10900.98,
   "avg_hold_days": 24.2,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 95,
     "avg_r_net": 0.1822
    },
    "2022": {
     "trades": 53,
     "avg_r_net": -0.0842
    },
    "2023": {
     "trades": 60,
     "avg_r_net": 0.133
    },
    "2024": {
     "trades": 92,
     "avg_r_net": 0.0361
    },
    "2025": {
     "trades": 24,
     "avg_r_net": -0.0584
    }
   }
  },
  "base_by_year": {
   "2021": 0.2723,
   "2022": 0.1095,
   "2023": 0.133,
   "2024": -0.115,
   "2025": -0.2019
  }
 },
 "sensitivity": {
  "base": 0.1025,
  "lookback=42,top_industries=1": 0.0136,
  "lookback=42": 0.0926,
  "lookback=42,top_industries=3": 0.0729,
  "top_industries=1": -0.0485,
  "top_industries=3": 0.058,
  "lookback=126,top_industries=1": 0.1288,
  "lookback=126": 0.1789,
  "lookback=126,top_industries=3": 0.1672
 },
 "pbo": {
  "pbo": 0.5754,
  "splits": 252,
  "median_logit": 0.0
 },
 "halves": {
  "top100": 0.1699,
  "next100": 0.0375
 },
 "top5_symbols": [
  "ABB",
  "DLF",
  "COCHINSHIP",
  "ADANIENT",
  "TATASTEEL"
 ],
 "suspect_windows": {
  "trades_dropped": 0,
  "their_avg_r_net": null,
  "avg_r_net_if_kept": 0.1025
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
