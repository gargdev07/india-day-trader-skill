# lowvol_momentum@1: validation stage

Experiment E00234, 2026-11-10. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0869 | yes |
| costs x2.0 | avg net R > 0 | 0.1474 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.1717 | yes |
| walk-forward out of sample | avg net R > 0 | 0.0941 | yes |
| positive years (base rules) | >= 3 of 5 | 4 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.4683 | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.1313, 'next100': 0.3007} | yes |
| without the 5 best stocks | avg net R > 0 | 0.1386 | yes |

```json
{
 "base": {
  "trades": 503,
  "win_rate": 0.5328,
  "avg_r": 0.2338,
  "avg_r_net": 0.1906,
  "sum_r_net": 95.85,
  "profit_factor": 1.576,
  "max_drawdown_r": 18.03,
  "net_inr": 90573.45,
  "costs_inr": 20140.69,
  "avg_hold_days": 25.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.2761
   },
   "2021": {
    "trades": 117,
    "avg_r_net": 0.3143
   },
   "2022": {
    "trades": 65,
    "avg_r_net": -0.1825
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3763
   },
   "2024": {
    "trades": 114,
    "avg_r_net": 0.0539
   },
   "2025": {
    "trades": 48,
    "avg_r_net": 0.2057
   }
  },
  "performance": {
   "trades": 503,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 1.241,
   "sortino": 3.251,
   "recovery_factor": 5.315,
   "worst_trade_r": -1.4696,
   "tail_loss_5pct_r": -1.0917,
   "worst_month_r": -5.491,
   "round_trips_per_year": 94.3,
   "turnover_inr_per_year": 2128954.0,
   "cost_to_gross_profit": 0.0786,
   "cost_to_total_gross": 0.1819,
   "exposure": 0.8014,
   "avg_open_positions": 6.871,
   "max_consecutive_losses": 9,
   "positive_months": 0.5,
   "monthly": {
    "2020-07": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2020-08": {
     "trades": 1,
     "sum_r_net": -1.04,
     "net_inr": -1014.07
    },
    "2020-09": {
     "trades": 10,
     "sum_r_net": -3.341,
     "net_inr": -3091.63
    },
    "2020-10": {
     "trades": 11,
     "sum_r_net": 2.578,
     "net_inr": 2700.68
    },
    "2020-11": {
     "trades": 7,
     "sum_r_net": -1.158,
     "net_inr": -1259.84
    },
    "2020-12": {
     "trades": 10,
     "sum_r_net": 7.195,
     "net_inr": 6735.29
    },
    "2021-01": {
     "trades": 13,
     "sum_r_net": 6.151,
     "net_inr": 6214.7
    },
    "2021-02": {
     "trades": 7,
     "sum_r_net": -2.107,
     "net_inr": -1926.25
    },
    "2021-03": {
     "trades": 11,
     "sum_r_net": -2.154,
     "net_inr": -1893.43
    },
    "2021-04": {
     "trades": 10,
     "sum_r_net": 1.875,
     "net_inr": 1721.06
    },
    "2021-05": {
     "trades": 9,
     "sum_r_net": 5.597,
     "net_inr": 5296.03
    },
    "2021-06": {
     "trades": 10,
     "sum_r_net": 1.494,
     "net_inr": 1321.08
    },
    "2021-07": {
     "trades": 10,
     "sum_r_net": 6.645,
     "net_inr": 6098.95
    },
    "2021-08": {
     "trades": 14,
     "sum_r_net": 10.405,
     "net_inr": 9941.89
    },
    "2021-09": {
     "trades": 8,
     "sum_r_net": 8.429,
     "net_inr": 8353.86
    },
    "2021-10": {
     "trades": 7,
     "sum_r_net": 4.122,
     "net_inr": 3552.46
    },
    "2021-11": {
     "trades": 11,
     "sum_r_net": -0.35,
     "net_inr": -240.21
    },
    "2021-12": {
     "trades": 7,
     "sum_r_net": -1.617,
     "net_inr": -1060.68
    },
    "2022-01": {
     "trades": 16,
     "sum_r_net": 1.308,
     "net_inr": 1637.27
    },
    "2022-02": {
     "trades": 7,
     "sum_r_net": 0.098,
     "net_inr": 14.55
    },
    "2022-03": {
     "trades": 5,
     "sum_r_net": -0.77,
     "net_inr": -517.11
    },
    "2022-04": {
     "trades": 5,
     "sum_r_net": -5.491,
     "net_inr": -4986.86
    },
    "2022-05": {
     "trades": 4,
     "sum_r_net": 3.047,
     "net_inr": 2932.76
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
     "sum_r_net": -1.047,
     "net_inr": -912.54
    },
    "2022-09": {
     "trades": 14,
     "sum_r_net": 4.171,
     "net_inr": 3798.51
    },
    "2022-10": {
     "trades": 4,
     "sum_r_net": 0.665,
     "net_inr": 512.44
    },
    "2022-11": {
     "trades": 3,
     "sum_r_net": -3.148,
     "net_inr": -2945.96
    },
    "2022-12": {
     "trades": 11,
     "sum_r_net": -2.242,
     "net_inr": -2192.85
    },
    "2023-01": {
     "trades": 9,
     "sum_r_net": -5.041,
     "net_inr": -4899.65
    },
    "2023-02": {
     "trades": 7,
     "sum_r_net": 1.795,
     "net_inr": 1785.26
    },
    "2023-03": {
     "trades": 12,
     "sum_r_net": -1.933,
     "net_inr": -1968.4
    },
    "2023-04": {
     "trades": 7,
     "sum_r_net": 1.301,
     "net_inr": 1276.93
    },
    "2023-05": {
     "trades": 3,
     "sum_r_net": -3.169,
     "net_inr": -3089.72
    },
    "2023-06": {
     "trades": 7,
     "sum_r_net": 8.569,
     "net_inr": 8272.18
    },
    "2023-07": {
     "trades": 11,
     "sum_r_net": 11.993,
     "net_inr": 11653.78
    },
    "2023-08": {
     "trades": 11,
     "sum_r_net": 8.468,
     "net_inr": 7384.39
    },
    "2023-09": {
     "trades": 9,
     "sum_r_net": 2.503,
     "net_inr": 2398.3
    },
    "2023-10": {
     "trades": 13,
     "sum_r_net": -1.709,
     "net_inr": -1689.78
    },
    "2023-11": {
     "trades": 7,
     "sum_r_net": -2.014,
     "net_inr": -1954.21
    },
    "2023-12": {
     "trades": 10,
     "sum_r_net": 7.231,
     "net_inr": 6880.67
    },
    "2024-01": {
     "trades": 11,
     "sum_r_net": 10.428,
     "net_inr": 10063.99
    },
    "2024-02": {
     "trades": 8,
     "sum_r_net": 9.786,
     "net_inr": 9159.52
    },
    "2024-03": {
     "trades": 13,
     "sum_r_net": 6.237,
     "net_inr": 5828.14
    },
    "2024-04": {
     "trades": 9,
     "sum_r_net": 0.06,
     "net_inr": -327.23
    },
    "2024-05": {
     "trades": 13,
     "sum_r_net": 0.614,
     "net_inr": -405.08
    },
    "2024-06": {
     "trades": 14,
     "sum_r_net": -3.349,
     "net_inr": -3409.95
    },
    "2024-07": {
     "trades": 5,
     "sum_r_net": -3.386,
     "net_inr": -2578.86
    },
    "2024-08": {
     "trades": 6,
     "sum_r_net": 4.22,
     "net_inr": 4171.77
    },
    "2024-09": {
     "trades": 11,
     "sum_r_net": -0.954,
     "net_inr": -1618.53
    },
    "2024-10": {
     "trades": 12,
     "sum_r_net": -0.946,
     "net_inr": -1344.41
    },
    "2024-11": {
     "trades": 6,
     "sum_r_net": -4.0,
     "net_inr": -3681.02
    },
    "2024-12": {
     "trades": 7,
     "sum_r_net": 0.46,
     "net_inr": 577.65
    },
    "2025-01": {
     "trades": 8,
     "sum_r_net": -0.498,
     "net_inr": -608.0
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
     "trades": 1,
     "sum_r_net": -1.045,
     "net_inr": -988.86
    },
    "2025-06": {
     "trades": 9,
     "sum_r_net": -0.912,
     "net_inr": -1155.97
    },
    "2025-07": {
     "trades": 13,
     "sum_r_net": 3.987,
     "net_inr": 3685.94
    },
    "2025-08": {
     "trades": 7,
     "sum_r_net": -1.418,
     "net_inr": -1003.75
    },
    "2025-09": {
     "trades": 10,
     "sum_r_net": 2.89,
     "net_inr": 2985.98
    },
    "2025-10": {
     "trades": 8,
     "sum_r_net": 6.373,
     "net_inr": 6382.27
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.1906,
  "lower": 0.0869,
  "upper": 0.2953,
  "p_le_0": 0.001,
  "blocks": 58
 },
 "stress_costs": {
  "trades": 503,
  "win_rate": 0.5189,
  "avg_r": 0.2338,
  "avg_r_net": 0.1474,
  "sum_r_net": 74.12,
  "profit_factor": 1.42,
  "max_drawdown_r": 22.26,
  "net_inr": 70432.76,
  "costs_inr": 40281.38,
  "avg_hold_days": 25.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.2364
   },
   "2021": {
    "trades": 117,
    "avg_r_net": 0.2738
   },
   "2022": {
    "trades": 65,
    "avg_r_net": -0.2257
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3287
   },
   "2024": {
    "trades": 114,
    "avg_r_net": 0.0133
   },
   "2025": {
    "trades": 48,
    "avg_r_net": 0.1562
   }
  }
 },
 "stress_slippage": {
  "trades": 503,
  "win_rate": 0.5308,
  "avg_r": 0.2147,
  "avg_r_net": 0.1717,
  "sum_r_net": 86.36,
  "profit_factor": 1.512,
  "max_drawdown_r": 19.54,
  "net_inr": 81418.23,
  "costs_inr": 20019.24,
  "avg_hold_days": 25.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.2587
   },
   "2021": {
    "trades": 117,
    "avg_r_net": 0.2971
   },
   "2022": {
    "trades": 65,
    "avg_r_net": -0.1978
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3526
   },
   "2024": {
    "trades": 114,
    "avg_r_net": 0.037
   },
   "2025": {
    "trades": 48,
    "avg_r_net": 0.1829
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 503,
  "win_rate": 0.5189,
  "avg_r": 0.188,
  "avg_r_net": 0.1454,
  "sum_r_net": 73.12,
  "profit_factor": 1.425,
  "max_drawdown_r": 21.64,
  "net_inr": 69498.87,
  "costs_inr": 19867.46,
  "avg_hold_days": 25.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 49,
    "avg_r_net": 0.2343
   },
   "2021": {
    "trades": 117,
    "avg_r_net": 0.273
   },
   "2022": {
    "trades": 65,
    "avg_r_net": -0.2191
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3195
   },
   "2024": {
    "trades": 114,
    "avg_r_net": 0.0135
   },
   "2025": {
    "trades": 48,
    "avg_r_net": 0.151
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "top=12,winners_share=0.2",
   "2022": "top=12",
   "2023": "top=8,winners_share=0.2",
   "2024": "top=12,winners_share=0.2",
   "2025": "top=12"
  },
  "oos": {
   "trades": 500,
   "win_rate": 0.486,
   "avg_r": 0.1347,
   "avg_r_net": 0.0941,
   "sum_r_net": 47.06,
   "profit_factor": 1.247,
   "max_drawdown_r": 25.81,
   "net_inr": 47510.52,
   "costs_inr": 18815.39,
   "avg_hold_days": 25.2,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 142,
     "avg_r_net": 0.2391
    },
    "2022": {
     "trades": 79,
     "avg_r_net": -0.1897
    },
    "2023": {
     "trades": 88,
     "avg_r_net": 0.3155
    },
    "2024": {
     "trades": 134,
     "avg_r_net": -0.109
    },
    "2025": {
     "trades": 57,
     "avg_r_net": 0.262
    }
   }
  },
  "base_by_year": {
   "2021": 0.3143,
   "2022": -0.1825,
   "2023": 0.3763,
   "2024": 0.0539,
   "2025": 0.2057
  }
 },
 "sensitivity": {
  "base": 0.1906,
  "top=8,winners_share=0.2": 0.1804,
  "top=8": 0.1728,
  "top=8,winners_share=0.4": 0.1208,
  "winners_share=0.2": 0.1679,
  "winners_share=0.4": 0.1313,
  "top=12,winners_share=0.2": 0.1646,
  "top=12": 0.2108,
  "top=12,winners_share=0.4": 0.1164
 },
 "pbo": {
  "pbo": 0.4683,
  "splits": 252,
  "median_logit": 0.4055
 },
 "halves": {
  "top100": 0.1313,
  "next100": 0.3007
 },
 "top5_symbols": [
  "HAL",
  "RECLTD",
  "MINDTREE",
  "SILVERBEES",
  "TRENT"
 ],
 "suspect_windows": {
  "trades_dropped": 0,
  "their_avg_r_net": null,
  "avg_r_net_if_kept": 0.1906
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
