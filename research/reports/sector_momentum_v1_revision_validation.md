# sector_momentum@1: revision_validation stage

Experiment E00053, 2026-11-05. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | -0.0528 | **no** |
| costs x2.0 | avg net R > 0 | 0.0497 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.0722 | yes |
| walk-forward out of sample | avg net R > 0 | 0.1323 | yes |
| positive years (base rules) | >= 3 of 5 | 3 | yes |
| parameter neighbours positive | >= 70 % | 89 % | yes |
| PBO (CSCV) | <= 0.3 | 0.2143 | yes |
| both universe halves | avg net R > 0 | {'top100': 0.1917, 'next100': -0.0192} | **no** |
| without the 5 best stocks | avg net R > 0 | -0.0197 | **no** |

```json
{
 "base": {
  "trades": 265,
  "win_rate": 0.4566,
  "avg_r": 0.1204,
  "avg_r_net": 0.085,
  "sum_r_net": 22.54,
  "profit_factor": 1.217,
  "max_drawdown_r": 18.22,
  "net_inr": 22705.28,
  "costs_inr": 8864.24,
  "avg_hold_days": 24.7,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 25,
    "avg_r_net": 0.383
   },
   "2021": {
    "trades": 59,
    "avg_r_net": 0.2833
   },
   "2022": {
    "trades": 39,
    "avg_r_net": 0.0878
   },
   "2023": {
    "trades": 60,
    "avg_r_net": 0.133
   },
   "2024": {
    "trades": 61,
    "avg_r_net": -0.1789
   },
   "2025": {
    "trades": 21,
    "avg_r_net": -0.2019
   }
  },
  "performance": {
   "trades": 265,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 0.431,
   "sortino": 0.847,
   "recovery_factor": 1.237,
   "worst_trade_r": -1.0965,
   "tail_loss_5pct_r": -1.0541,
   "worst_month_r": -5.176,
   "round_trips_per_year": 49.7,
   "turnover_inr_per_year": 817996.0,
   "cost_to_gross_profit": 0.0707,
   "cost_to_total_gross": 0.2808,
   "exposure": 0.8014,
   "avg_open_positions": 3.498,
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
     "trades": 5,
     "sum_r_net": -1.078,
     "net_inr": -942.32
    },
    "2021-07": {
     "trades": 3,
     "sum_r_net": 3.268,
     "net_inr": 3233.74
    },
    "2021-08": {
     "trades": 7,
     "sum_r_net": 0.86,
     "net_inr": 921.03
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
     "sum_r_net": -1.718,
     "net_inr": -1595.08
    },
    "2022-01": {
     "trades": 3,
     "sum_r_net": -2.493,
     "net_inr": -2441.99
    },
    "2022-02": {
     "trades": 6,
     "sum_r_net": -3.864,
     "net_inr": -3587.13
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
     "trades": 6,
     "sum_r_net": -1.959,
     "net_inr": -1820.68
    },
    "2024-06": {
     "trades": 6,
     "sum_r_net": 0.732,
     "net_inr": 1160.79
    },
    "2024-07": {
     "trades": 4,
     "sum_r_net": -0.623,
     "net_inr": -642.83
    },
    "2024-08": {
     "trades": 6,
     "sum_r_net": 1.157,
     "net_inr": 961.45
    },
    "2024-09": {
     "trades": 5,
     "sum_r_net": 0.168,
     "net_inr": 211.53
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
  "mean": 0.085,
  "lower": -0.0528,
  "upper": 0.2223,
  "p_le_0": 0.1588,
  "blocks": 54
 },
 "stress_costs": {
  "trades": 265,
  "win_rate": 0.4415,
  "avg_r": 0.1204,
  "avg_r_net": 0.0497,
  "sum_r_net": 13.18,
  "profit_factor": 1.121,
  "max_drawdown_r": 20.74,
  "net_inr": 13841.04,
  "costs_inr": 17728.48,
  "avg_hold_days": 24.7,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 25,
    "avg_r_net": 0.3475
   },
   "2021": {
    "trades": 59,
    "avg_r_net": 0.2493
   },
   "2022": {
    "trades": 39,
    "avg_r_net": 0.0506
   },
   "2023": {
    "trades": 60,
    "avg_r_net": 0.0961
   },
   "2024": {
    "trades": 61,
    "avg_r_net": -0.2119
   },
   "2025": {
    "trades": 21,
    "avg_r_net": -0.2394
   }
  }
 },
 "stress_slippage": {
  "trades": 265,
  "win_rate": 0.4491,
  "avg_r": 0.1074,
  "avg_r_net": 0.0722,
  "sum_r_net": 19.14,
  "profit_factor": 1.183,
  "max_drawdown_r": 18.94,
  "net_inr": 19934.16,
  "costs_inr": 8822.33,
  "avg_hold_days": 24.7,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 25,
    "avg_r_net": 0.3682
   },
   "2021": {
    "trades": 59,
    "avg_r_net": 0.2704
   },
   "2022": {
    "trades": 39,
    "avg_r_net": 0.0732
   },
   "2023": {
    "trades": 60,
    "avg_r_net": 0.1186
   },
   "2024": {
    "trades": 61,
    "avg_r_net": -0.1892
   },
   "2025": {
    "trades": 21,
    "avg_r_net": -0.2123
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 265,
  "win_rate": 0.4415,
  "avg_r": 0.0893,
  "avg_r_net": 0.0541,
  "sum_r_net": 14.34,
  "profit_factor": 1.135,
  "max_drawdown_r": 19.97,
  "net_inr": 16165.46,
  "costs_inr": 8772.33,
  "avg_hold_days": 24.7,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 25,
    "avg_r_net": 0.3467
   },
   "2021": {
    "trades": 59,
    "avg_r_net": 0.2523
   },
   "2022": {
    "trades": 39,
    "avg_r_net": 0.0533
   },
   "2023": {
    "trades": 60,
    "avg_r_net": 0.0983
   },
   "2024": {
    "trades": 61,
    "avg_r_net": -0.2033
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
   "2023": "lookback=126",
   "2024": "lookback=126,top_industries=3",
   "2025": "lookback=126"
  },
  "oos": {
   "trades": 320,
   "win_rate": 0.5062,
   "avg_r": 0.1682,
   "avg_r_net": 0.1323,
   "sum_r_net": 42.32,
   "profit_factor": 1.338,
   "max_drawdown_r": 18.74,
   "net_inr": 40366.21,
   "costs_inr": 10843.93,
   "avg_hold_days": 24.5,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 93,
     "avg_r_net": 0.1938
    },
    "2022": {
     "trades": 50,
     "avg_r_net": -0.0317
    },
    "2023": {
     "trades": 61,
     "avg_r_net": 0.2331
    },
    "2024": {
     "trades": 92,
     "avg_r_net": 0.142
    },
    "2025": {
     "trades": 24,
     "avg_r_net": -0.0584
    }
   }
  },
  "base_by_year": {
   "2021": 0.2833,
   "2022": 0.0878,
   "2023": 0.133,
   "2024": -0.1789,
   "2025": -0.2019
  }
 },
 "sensitivity": {
  "base": 0.085,
  "lookback=42,top_industries=1": 0.0235,
  "lookback=42": 0.0943,
  "lookback=42,top_industries=3": 0.0814,
  "top_industries=1": -0.039,
  "top_industries=3": 0.0684,
  "lookback=126,top_industries=1": 0.2225,
  "lookback=126": 0.2169,
  "lookback=126,top_industries=3": 0.1997
 },
 "pbo": {
  "pbo": 0.2143,
  "splits": 252,
  "median_logit": 0.8473
 },
 "halves": {
  "top100": 0.1917,
  "next100": -0.0192
 },
 "top5_symbols": [
  "ADANIPOWER",
  "DLF",
  "ADANIENT",
  "TATASTEEL",
  "JINDALSAW"
 ],
 "suspect_windows": {
  "trades_dropped": 0,
  "their_avg_r_net": null,
  "avg_r_net_if_kept": 0.085
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
