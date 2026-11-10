# residual_momentum@1: revision_validation stage

Experiment E00250, 2026-11-11. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0162 | yes |
| costs x2.0 | avg net R > 0 | 0.0747 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.0989 | yes |
| walk-forward out of sample | avg net R > 0 | 0.0343 | yes |
| positive years (base rules) | >= 3 of 5 | 3 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.9048 | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.0866, 'next100': 0.1529} | yes |
| without the 5 best stocks | avg net R > 0 | 0.0698 | yes |

```json
{
 "base": {
  "trades": 506,
  "win_rate": 0.5198,
  "avg_r": 0.1577,
  "avg_r_net": 0.1162,
  "sum_r_net": 58.8,
  "profit_factor": 1.373,
  "max_drawdown_r": 20.03,
  "net_inr": 56745.53,
  "costs_inr": 19764.11,
  "avg_hold_days": 26.1,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.5531
   },
   "2021": {
    "trades": 118,
    "avg_r_net": 0.1174
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.0653
   },
   "2023": {
    "trades": 107,
    "avg_r_net": 0.316
   },
   "2024": {
    "trades": 116,
    "avg_r_net": -0.0991
   },
   "2025": {
    "trades": 47,
    "avg_r_net": 0.0006
   }
  },
  "performance": {
   "trades": 506,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 0.816,
   "sortino": 1.601,
   "recovery_factor": 2.936,
   "worst_trade_r": -2.2249,
   "tail_loss_5pct_r": -1.1303,
   "worst_month_r": -7.796,
   "round_trips_per_year": 94.8,
   "turnover_inr_per_year": 2049417.0,
   "cost_to_gross_profit": 0.0911,
   "cost_to_total_gross": 0.2583,
   "exposure": 0.8014,
   "avg_open_positions": 7.03,
   "max_consecutive_losses": 16,
   "positive_months": 0.4531,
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
     "sum_r_net": 5.533,
     "net_inr": 5421.44
    },
    "2020-10": {
     "trades": 9,
     "sum_r_net": 5.269,
     "net_inr": 5119.89
    },
    "2020-11": {
     "trades": 9,
     "sum_r_net": -3.205,
     "net_inr": -3111.72
    },
    "2020-12": {
     "trades": 11,
     "sum_r_net": 12.783,
     "net_inr": 11941.27
    },
    "2021-01": {
     "trades": 10,
     "sum_r_net": 5.683,
     "net_inr": 5498.12
    },
    "2021-02": {
     "trades": 7,
     "sum_r_net": -2.604,
     "net_inr": -2483.04
    },
    "2021-03": {
     "trades": 11,
     "sum_r_net": 3.162,
     "net_inr": 3173.82
    },
    "2021-04": {
     "trades": 9,
     "sum_r_net": 3.207,
     "net_inr": 3152.12
    },
    "2021-05": {
     "trades": 11,
     "sum_r_net": -0.934,
     "net_inr": -1226.37
    },
    "2021-06": {
     "trades": 9,
     "sum_r_net": 3.91,
     "net_inr": 3636.39
    },
    "2021-07": {
     "trades": 10,
     "sum_r_net": 5.924,
     "net_inr": 5581.05
    },
    "2021-08": {
     "trades": 16,
     "sum_r_net": -6.578,
     "net_inr": -6405.69
    },
    "2021-09": {
     "trades": 4,
     "sum_r_net": 4.113,
     "net_inr": 3850.88
    },
    "2021-10": {
     "trades": 11,
     "sum_r_net": -0.895,
     "net_inr": -962.81
    },
    "2021-11": {
     "trades": 11,
     "sum_r_net": -0.768,
     "net_inr": -778.03
    },
    "2021-12": {
     "trades": 9,
     "sum_r_net": -0.077,
     "net_inr": 23.4
    },
    "2022-01": {
     "trades": 10,
     "sum_r_net": 5.389,
     "net_inr": 5353.36
    },
    "2022-02": {
     "trades": 11,
     "sum_r_net": 4.01,
     "net_inr": 3987.89
    },
    "2022-03": {
     "trades": 7,
     "sum_r_net": -3.065,
     "net_inr": -2672.24
    },
    "2022-04": {
     "trades": 5,
     "sum_r_net": -5.39,
     "net_inr": -5216.95
    },
    "2022-05": {
     "trades": 5,
     "sum_r_net": 0.799,
     "net_inr": 812.54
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
     "net_inr": -1041.27
    },
    "2022-09": {
     "trades": 11,
     "sum_r_net": 1.547,
     "net_inr": 1549.64
    },
    "2022-10": {
     "trades": 8,
     "sum_r_net": 2.069,
     "net_inr": 2143.26
    },
    "2022-11": {
     "trades": 2,
     "sum_r_net": -2.096,
     "net_inr": -2007.17
    },
    "2022-12": {
     "trades": 14,
     "sum_r_net": 0.082,
     "net_inr": 774.21
    },
    "2023-01": {
     "trades": 6,
     "sum_r_net": -2.455,
     "net_inr": -2371.14
    },
    "2023-02": {
     "trades": 8,
     "sum_r_net": -0.064,
     "net_inr": -76.54
    },
    "2023-03": {
     "trades": 13,
     "sum_r_net": -1.708,
     "net_inr": -1701.81
    },
    "2023-04": {
     "trades": 6,
     "sum_r_net": 2.192,
     "net_inr": 2172.35
    },
    "2023-05": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2023-06": {
     "trades": 10,
     "sum_r_net": 11.131,
     "net_inr": 10584.09
    },
    "2023-07": {
     "trades": 9,
     "sum_r_net": 8.84,
     "net_inr": 8566.21
    },
    "2023-08": {
     "trades": 14,
     "sum_r_net": -3.423,
     "net_inr": -3019.44
    },
    "2023-09": {
     "trades": 5,
     "sum_r_net": 0.955,
     "net_inr": 971.0
    },
    "2023-10": {
     "trades": 12,
     "sum_r_net": 2.042,
     "net_inr": 1954.04
    },
    "2023-11": {
     "trades": 8,
     "sum_r_net": 3.659,
     "net_inr": 3418.7
    },
    "2023-12": {
     "trades": 12,
     "sum_r_net": 4.769,
     "net_inr": 4539.33
    },
    "2024-01": {
     "trades": 10,
     "sum_r_net": 5.41,
     "net_inr": 5395.97
    },
    "2024-02": {
     "trades": 8,
     "sum_r_net": 6.115,
     "net_inr": 5935.63
    },
    "2024-03": {
     "trades": 16,
     "sum_r_net": -4.867,
     "net_inr": -4846.33
    },
    "2024-04": {
     "trades": 5,
     "sum_r_net": -1.503,
     "net_inr": -1479.98
    },
    "2024-05": {
     "trades": 14,
     "sum_r_net": -1.595,
     "net_inr": -1350.09
    },
    "2024-06": {
     "trades": 11,
     "sum_r_net": -7.796,
     "net_inr": -7557.81
    },
    "2024-07": {
     "trades": 4,
     "sum_r_net": 0.843,
     "net_inr": 758.72
    },
    "2024-08": {
     "trades": 11,
     "sum_r_net": 5.639,
     "net_inr": 5133.04
    },
    "2024-09": {
     "trades": 7,
     "sum_r_net": -0.266,
     "net_inr": -224.38
    },
    "2024-10": {
     "trades": 16,
     "sum_r_net": -2.791,
     "net_inr": -3315.14
    },
    "2024-11": {
     "trades": 8,
     "sum_r_net": -4.484,
     "net_inr": -3958.91
    },
    "2024-12": {
     "trades": 7,
     "sum_r_net": -1.796,
     "net_inr": -1650.81
    },
    "2025-01": {
     "trades": 7,
     "sum_r_net": 3.098,
     "net_inr": 2840.82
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
     "trades": 12,
     "sum_r_net": -1.913,
     "net_inr": -2040.14
    },
    "2025-07": {
     "trades": 12,
     "sum_r_net": 2.873,
     "net_inr": 2888.53
    },
    "2025-08": {
     "trades": 6,
     "sum_r_net": -0.05,
     "net_inr": -59.34
    },
    "2025-09": {
     "trades": 10,
     "sum_r_net": -1.312,
     "net_inr": -1306.95
    },
    "2025-10": {
     "trades": 7,
     "sum_r_net": 0.431,
     "net_inr": 431.92
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.1162,
  "lower": 0.0162,
  "upper": 0.219,
  "p_le_0": 0.026,
  "blocks": 55
 },
 "stress_costs": {
  "trades": 506,
  "win_rate": 0.502,
  "avg_r": 0.1577,
  "avg_r_net": 0.0747,
  "sum_r_net": 37.78,
  "profit_factor": 1.226,
  "max_drawdown_r": 24.05,
  "net_inr": 36981.42,
  "costs_inr": 39528.22,
  "avg_hold_days": 26.1,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.5141
   },
   "2021": {
    "trades": 118,
    "avg_r_net": 0.0792
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.1086
   },
   "2023": {
    "trades": 107,
    "avg_r_net": 0.2708
   },
   "2024": {
    "trades": 116,
    "avg_r_net": -0.1386
   },
   "2025": {
    "trades": 47,
    "avg_r_net": -0.0461
   }
  }
 },
 "stress_slippage": {
  "trades": 506,
  "win_rate": 0.5099,
  "avg_r": 0.1403,
  "avg_r_net": 0.0989,
  "sum_r_net": 50.06,
  "profit_factor": 1.313,
  "max_drawdown_r": 21.26,
  "net_inr": 48377.58,
  "costs_inr": 19658.07,
  "avg_hold_days": 26.1,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.534
   },
   "2021": {
    "trades": 118,
    "avg_r_net": 0.1031
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.0816
   },
   "2023": {
    "trades": 107,
    "avg_r_net": 0.2943
   },
   "2024": {
    "trades": 116,
    "avg_r_net": -0.1143
   },
   "2025": {
    "trades": 47,
    "avg_r_net": -0.0186
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 506,
  "win_rate": 0.502,
  "avg_r": 0.1159,
  "avg_r_net": 0.0749,
  "sum_r_net": 37.91,
  "profit_factor": 1.232,
  "max_drawdown_r": 23.53,
  "net_inr": 37353.52,
  "costs_inr": 19493.98,
  "avg_hold_days": 26.1,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.5087
   },
   "2021": {
    "trades": 118,
    "avg_r_net": 0.0829
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.1044
   },
   "2023": {
    "trades": 107,
    "avg_r_net": 0.2639
   },
   "2024": {
    "trades": 116,
    "avg_r_net": -0.1353
   },
   "2025": {
    "trades": 47,
    "avg_r_net": -0.0454
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "top=8",
   "2022": "top=8",
   "2023": "top=8",
   "2024": "lookback=189,top=12",
   "2025": "lookback=189,top=12"
  },
  "oos": {
   "trades": 433,
   "win_rate": 0.4896,
   "avg_r": 0.0761,
   "avg_r_net": 0.0343,
   "sum_r_net": 14.86,
   "profit_factor": 1.1,
   "max_drawdown_r": 25.23,
   "net_inr": 14483.12,
   "costs_inr": 16897.92,
   "avg_hold_days": 25.7,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 95,
     "avg_r_net": 0.1547
    },
    "2022": {
     "trades": 55,
     "avg_r_net": -0.0358
    },
    "2023": {
     "trades": 86,
     "avg_r_net": 0.2871
    },
    "2024": {
     "trades": 140,
     "avg_r_net": -0.1372
    },
    "2025": {
     "trades": 57,
     "avg_r_net": -0.0588
    }
   }
  },
  "base_by_year": {
   "2021": 0.1174,
   "2022": -0.0653,
   "2023": 0.316,
   "2024": -0.0991,
   "2025": 0.0006
  }
 },
 "sensitivity": {
  "base": 0.1162,
  "lookback=189,top=8": 0.1034,
  "lookback=189": 0.1202,
  "lookback=189,top=12": 0.1228,
  "top=8": 0.1279,
  "top=12": 0.1237,
  "lookback=315,top=8": 0.0647,
  "lookback=315": 0.11,
  "lookback=315,top=12": 0.1131
 },
 "pbo": {
  "pbo": 0.9048,
  "splits": 252,
  "median_logit": -0.8473
 },
 "halves": {
  "top100": 0.0866,
  "next100": 0.1529
 },
 "top5_symbols": [
  "DRREDDY",
  "CDSL",
  "RAMASTEEL",
  "BHARTIARTL",
  "HINDUNILVR"
 ],
 "suspect_windows": {
  "trades_dropped": 2,
  "their_avg_r_net": -3.0625,
  "avg_r_net_if_kept": 0.1037
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
