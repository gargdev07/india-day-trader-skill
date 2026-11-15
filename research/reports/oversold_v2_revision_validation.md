# oversold@2: revision_validation stage

Experiment E00309, 2026-11-16. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | -0.0067 | **no** |
| costs x2.0 | avg net R > 0 | 0.0042 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.0349 | yes |
| walk-forward out of sample | avg net R > 0 | 0.0532 | yes |
| positive years (base rules) | >= 3 of 5 | 3 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | None | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.0583, 'next100': 0.0705} | yes |
| without the 5 best stocks | avg net R > 0 | 0.0522 | yes |

```json
{
 "base": {
  "trades": 2714,
  "win_rate": 0.5214,
  "avg_r": 0.1249,
  "avg_r_net": 0.0645,
  "sum_r_net": 175.09,
  "profit_factor": 1.177,
  "max_drawdown_r": 82.43,
  "net_inr": 175083.8,
  "costs_inr": 158682.03,
  "avg_hold_days": 4.8,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 92,
    "avg_r_net": 0.3863
   },
   "2021": {
    "trades": 334,
    "avg_r_net": 0.051
   },
   "2022": {
    "trades": 783,
    "avg_r_net": -0.0158
   },
   "2023": {
    "trades": 446,
    "avg_r_net": -0.0093
   },
   "2024": {
    "trades": 496,
    "avg_r_net": 0.0162
   },
   "2025": {
    "trades": 563,
    "avg_r_net": 0.2326
   }
  },
  "performance": {
   "trades": 2714,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 0.637,
   "sortino": 1.105,
   "recovery_factor": 2.124,
   "worst_trade_r": -3.271,
   "tail_loss_5pct_r": -1.2301,
   "worst_month_r": -41.938,
   "round_trips_per_year": 508.6,
   "turnover_inr_per_year": 20617004.0,
   "cost_to_gross_profit": 0.1303,
   "cost_to_total_gross": 0.4754,
   "exposure": 0.8035,
   "avg_open_positions": 8.116,
   "max_consecutive_losses": 70,
   "positive_months": 0.6406,
   "monthly": {
    "2020-07": {
     "trades": 4,
     "sum_r_net": 2.436,
     "net_inr": 2388.48
    },
    "2020-08": {
     "trades": 3,
     "sum_r_net": 0.947,
     "net_inr": 932.72
    },
    "2020-09": {
     "trades": 33,
     "sum_r_net": -0.148,
     "net_inr": -266.57
    },
    "2020-10": {
     "trades": 34,
     "sum_r_net": 18.936,
     "net_inr": 18461.65
    },
    "2020-11": {
     "trades": 14,
     "sum_r_net": 9.89,
     "net_inr": 9718.82
    },
    "2020-12": {
     "trades": 4,
     "sum_r_net": 3.484,
     "net_inr": 3459.42
    },
    "2021-01": {
     "trades": 5,
     "sum_r_net": -4.345,
     "net_inr": -4216.83
    },
    "2021-02": {
     "trades": 12,
     "sum_r_net": 5.439,
     "net_inr": 5376.05
    },
    "2021-03": {
     "trades": 15,
     "sum_r_net": 5.54,
     "net_inr": 5252.05
    },
    "2021-04": {
     "trades": 29,
     "sum_r_net": 2.615,
     "net_inr": 2694.03
    },
    "2021-05": {
     "trades": 7,
     "sum_r_net": 4.735,
     "net_inr": 4490.76
    },
    "2021-06": {
     "trades": 3,
     "sum_r_net": 1.994,
     "net_inr": 1940.49
    },
    "2021-07": {
     "trades": 11,
     "sum_r_net": -3.711,
     "net_inr": -3627.89
    },
    "2021-08": {
     "trades": 71,
     "sum_r_net": -2.11,
     "net_inr": -2044.36
    },
    "2021-09": {
     "trades": 14,
     "sum_r_net": 7.209,
     "net_inr": 6966.72
    },
    "2021-10": {
     "trades": 22,
     "sum_r_net": -5.417,
     "net_inr": -5344.48
    },
    "2021-11": {
     "trades": 48,
     "sum_r_net": -14.168,
     "net_inr": -13989.99
    },
    "2021-12": {
     "trades": 93,
     "sum_r_net": 16.043,
     "net_inr": 15309.28
    },
    "2022-01": {
     "trades": 31,
     "sum_r_net": -17.348,
     "net_inr": -16712.1
    },
    "2022-02": {
     "trades": 95,
     "sum_r_net": -5.188,
     "net_inr": -5966.18
    },
    "2022-03": {
     "trades": 116,
     "sum_r_net": 35.733,
     "net_inr": 34954.87
    },
    "2022-04": {
     "trades": 12,
     "sum_r_net": -8.148,
     "net_inr": -7692.71
    },
    "2022-05": {
     "trades": 194,
     "sum_r_net": -41.938,
     "net_inr": -39104.54
    },
    "2022-06": {
     "trades": 126,
     "sum_r_net": 2.339,
     "net_inr": 1815.6
    },
    "2022-07": {
     "trades": 12,
     "sum_r_net": 0.239,
     "net_inr": -517.0
    },
    "2022-08": {
     "trades": 3,
     "sum_r_net": 4.17,
     "net_inr": 4151.24
    },
    "2022-09": {
     "trades": 17,
     "sum_r_net": -9.127,
     "net_inr": -8722.16
    },
    "2022-10": {
     "trades": 58,
     "sum_r_net": 13.808,
     "net_inr": 13909.45
    },
    "2022-11": {
     "trades": 39,
     "sum_r_net": 3.302,
     "net_inr": 3471.8
    },
    "2022-12": {
     "trades": 80,
     "sum_r_net": 12.326,
     "net_inr": 12122.61
    },
    "2023-01": {
     "trades": 61,
     "sum_r_net": -38.267,
     "net_inr": -36897.63
    },
    "2023-02": {
     "trades": 112,
     "sum_r_net": -14.031,
     "net_inr": -13245.0
    },
    "2023-03": {
     "trades": 101,
     "sum_r_net": 4.336,
     "net_inr": 3912.28
    },
    "2023-04": {
     "trades": 40,
     "sum_r_net": 35.711,
     "net_inr": 35382.91
    },
    "2023-05": {
     "trades": 15,
     "sum_r_net": -2.156,
     "net_inr": -2041.87
    },
    "2023-06": {
     "trades": 4,
     "sum_r_net": -0.721,
     "net_inr": -722.8
    },
    "2023-07": {
     "trades": 11,
     "sum_r_net": 2.729,
     "net_inr": 2676.77
    },
    "2023-08": {
     "trades": 18,
     "sum_r_net": -3.61,
     "net_inr": -3409.56
    },
    "2023-09": {
     "trades": 6,
     "sum_r_net": -0.881,
     "net_inr": -857.98
    },
    "2023-10": {
     "trades": 34,
     "sum_r_net": -4.972,
     "net_inr": -4800.83
    },
    "2023-11": {
     "trades": 42,
     "sum_r_net": 18.164,
     "net_inr": 17602.31
    },
    "2023-12": {
     "trades": 6,
     "sum_r_net": 0.239,
     "net_inr": 125.97
    },
    "2024-01": {
     "trades": 20,
     "sum_r_net": 0.81,
     "net_inr": 1465.96
    },
    "2024-02": {
     "trades": 27,
     "sum_r_net": -0.321,
     "net_inr": -290.97
    },
    "2024-03": {
     "trades": 45,
     "sum_r_net": 6.212,
     "net_inr": 5988.05
    },
    "2024-04": {
     "trades": 18,
     "sum_r_net": 0.803,
     "net_inr": 810.71
    },
    "2024-05": {
     "trades": 24,
     "sum_r_net": 0.664,
     "net_inr": 485.46
    },
    "2024-06": {
     "trades": 5,
     "sum_r_net": 8.128,
     "net_inr": 7990.24
    },
    "2024-07": {
     "trades": 6,
     "sum_r_net": 2.409,
     "net_inr": 2385.04
    },
    "2024-08": {
     "trades": 26,
     "sum_r_net": 9.122,
     "net_inr": 8995.01
    },
    "2024-09": {
     "trades": 27,
     "sum_r_net": -0.98,
     "net_inr": -939.41
    },
    "2024-10": {
     "trades": 108,
     "sum_r_net": -14.405,
     "net_inr": -13880.79
    },
    "2024-11": {
     "trades": 134,
     "sum_r_net": 7.589,
     "net_inr": 7218.6
    },
    "2024-12": {
     "trades": 37,
     "sum_r_net": -10.219,
     "net_inr": -9783.93
    },
    "2025-01": {
     "trades": 173,
     "sum_r_net": 25.686,
     "net_inr": 26236.11
    },
    "2025-02": {
     "trades": 93,
     "sum_r_net": 7.424,
     "net_inr": 8833.51
    },
    "2025-03": {
     "trades": 109,
     "sum_r_net": 62.372,
     "net_inr": 60783.01
    },
    "2025-04": {
     "trades": 25,
     "sum_r_net": 9.825,
     "net_inr": 9179.9
    },
    "2025-05": {
     "trades": 5,
     "sum_r_net": 0.861,
     "net_inr": 965.27
    },
    "2025-06": {
     "trades": 4,
     "sum_r_net": 1.713,
     "net_inr": 1232.19
    },
    "2025-07": {
     "trades": 23,
     "sum_r_net": -13.502,
     "net_inr": -12912.79
    },
    "2025-08": {
     "trades": 82,
     "sum_r_net": 0.417,
     "net_inr": 507.03
    },
    "2025-09": {
     "trades": 34,
     "sum_r_net": 16.318,
     "net_inr": 15911.12
    },
    "2025-10": {
     "trades": 34,
     "sum_r_net": 18.085,
     "net_inr": 16968.68
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.0645,
  "lower": -0.0067,
  "upper": 0.1398,
  "p_le_0": 0.067,
  "blocks": 64
 },
 "stress_costs": {
  "trades": 2714,
  "win_rate": 0.4963,
  "avg_r": 0.1249,
  "avg_r_net": 0.0042,
  "sum_r_net": 11.28,
  "profit_factor": 1.011,
  "max_drawdown_r": 161.55,
  "net_inr": 16401.77,
  "costs_inr": 317364.06,
  "avg_hold_days": 4.8,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 92,
    "avg_r_net": 0.3301
   },
   "2021": {
    "trades": 334,
    "avg_r_net": -0.0119
   },
   "2022": {
    "trades": 783,
    "avg_r_net": -0.0692
   },
   "2023": {
    "trades": 446,
    "avg_r_net": -0.077
   },
   "2024": {
    "trades": 496,
    "avg_r_net": -0.0465
   },
   "2025": {
    "trades": 563,
    "avg_r_net": 0.1714
   }
  }
 },
 "stress_slippage": {
  "trades": 2714,
  "win_rate": 0.5122,
  "avg_r": 0.0945,
  "avg_r_net": 0.0349,
  "sum_r_net": 94.74,
  "profit_factor": 1.094,
  "max_drawdown_r": 105.45,
  "net_inr": 98104.82,
  "costs_inr": 156742.35,
  "avg_hold_days": 4.8,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 92,
    "avg_r_net": 0.3545
   },
   "2021": {
    "trades": 334,
    "avg_r_net": 0.0197
   },
   "2022": {
    "trades": 783,
    "avg_r_net": -0.0401
   },
   "2023": {
    "trades": 446,
    "avg_r_net": -0.0429
   },
   "2024": {
    "trades": 496,
    "avg_r_net": -0.0139
   },
   "2025": {
    "trades": 563,
    "avg_r_net": 0.2007
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 2711,
  "win_rate": 0.4947,
  "avg_r": 0.0518,
  "avg_r_net": -0.0068,
  "sum_r_net": -18.47,
  "profit_factor": 0.982,
  "max_drawdown_r": 177.78,
  "net_inr": -12954.73,
  "costs_inr": 153776.0,
  "avg_hold_days": 4.8,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 92,
    "avg_r_net": 0.3127
   },
   "2021": {
    "trades": 334,
    "avg_r_net": -0.0232
   },
   "2022": {
    "trades": 783,
    "avg_r_net": -0.0738
   },
   "2023": {
    "trades": 444,
    "avg_r_net": -0.0931
   },
   "2024": {
    "trades": 496,
    "avg_r_net": -0.0551
   },
   "2025": {
    "trades": 562,
    "avg_r_net": 0.1548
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
   "trades": 2622,
   "win_rate": 0.5164,
   "avg_r": 0.1137,
   "avg_r_net": 0.0532,
   "sum_r_net": 139.54,
   "profit_factor": 1.145,
   "max_drawdown_r": 82.43,
   "net_inr": 140389.28,
   "costs_inr": 153604.11,
   "avg_hold_days": 4.8,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 334,
     "avg_r_net": 0.051
    },
    "2022": {
     "trades": 783,
     "avg_r_net": -0.0158
    },
    "2023": {
     "trades": 446,
     "avg_r_net": -0.0093
    },
    "2024": {
     "trades": 496,
     "avg_r_net": 0.0162
    },
    "2025": {
     "trades": 563,
     "avg_r_net": 0.2326
    }
   }
  },
  "base_by_year": {
   "2021": 0.051,
   "2022": -0.0158,
   "2023": -0.0093,
   "2024": 0.0162,
   "2025": 0.2326
  }
 },
 "sensitivity": {
  "base": 0.0645
 },
 "pbo": {
  "pbo": null,
  "splits": 0,
  "median_logit": null
 },
 "halves": {
  "top100": 0.0583,
  "next100": 0.0705
 },
 "top5_symbols": [
  "BSE",
  "IRB",
  "SHREECEM",
  "COCHINSHIP",
  "TATAPOWER"
 ],
 "suspect_windows": {
  "trades_dropped": 72,
  "their_avg_r_net": -0.0883,
  "avg_r_net_if_kept": 0.0606
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 1 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
