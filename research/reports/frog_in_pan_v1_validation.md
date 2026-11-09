# frog_in_pan@1: validation stage

Experiment E00231, 2026-11-10. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0132 | yes |
| costs x2.0 | avg net R > 0 | 0.0841 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.1077 | yes |
| walk-forward out of sample | avg net R > 0 | 0.0622 | yes |
| positive years (base rules) | >= 3 of 5 | 3 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.4048 | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.0253, 'next100': 0.286} | yes |
| without the 5 best stocks | avg net R > 0 | 0.029 | yes |

```json
{
 "base": {
  "trades": 506,
  "win_rate": 0.4842,
  "avg_r": 0.1622,
  "avg_r_net": 0.1232,
  "sum_r_net": 62.33,
  "profit_factor": 1.325,
  "max_drawdown_r": 32.39,
  "net_inr": 60709.02,
  "costs_inr": 18458.43,
  "avg_hold_days": 25.0,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.6837
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.2145
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.2111
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.3115
   },
   "2024": {
    "trades": 110,
    "avg_r_net": -0.2067
   },
   "2025": {
    "trades": 48,
    "avg_r_net": 0.1181
   }
  },
  "performance": {
   "trades": 506,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 0.778,
   "sortino": 1.813,
   "recovery_factor": 1.925,
   "worst_trade_r": -1.3766,
   "tail_loss_5pct_r": -1.0785,
   "worst_month_r": -6.952,
   "round_trips_per_year": 94.8,
   "turnover_inr_per_year": 1832881.0,
   "cost_to_gross_profit": 0.0742,
   "cost_to_total_gross": 0.2332,
   "exposure": 0.8163,
   "avg_open_positions": 6.759,
   "max_consecutive_losses": 12,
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
     "trades": 12,
     "sum_r_net": 7.329,
     "net_inr": 7285.66
    },
    "2020-10": {
     "trades": 9,
     "sum_r_net": 7.833,
     "net_inr": 7639.58
    },
    "2020-11": {
     "trades": 10,
     "sum_r_net": -1.177,
     "net_inr": -1203.69
    },
    "2020-12": {
     "trades": 11,
     "sum_r_net": 9.185,
     "net_inr": 8585.89
    },
    "2021-01": {
     "trades": 10,
     "sum_r_net": 8.926,
     "net_inr": 8479.41
    },
    "2021-02": {
     "trades": 8,
     "sum_r_net": 3.228,
     "net_inr": 2883.29
    },
    "2021-03": {
     "trades": 14,
     "sum_r_net": 2.02,
     "net_inr": 2151.14
    },
    "2021-04": {
     "trades": 7,
     "sum_r_net": -1.644,
     "net_inr": -1664.84
    },
    "2021-05": {
     "trades": 10,
     "sum_r_net": 8.804,
     "net_inr": 8422.08
    },
    "2021-06": {
     "trades": 10,
     "sum_r_net": 3.26,
     "net_inr": 3194.23
    },
    "2021-07": {
     "trades": 12,
     "sum_r_net": 6.112,
     "net_inr": 5813.25
    },
    "2021-08": {
     "trades": 14,
     "sum_r_net": -0.988,
     "net_inr": -857.65
    },
    "2021-09": {
     "trades": 6,
     "sum_r_net": -1.573,
     "net_inr": -1130.86
    },
    "2021-10": {
     "trades": 7,
     "sum_r_net": 1.349,
     "net_inr": 1217.16
    },
    "2021-11": {
     "trades": 11,
     "sum_r_net": 3.555,
     "net_inr": 3462.91
    },
    "2021-12": {
     "trades": 9,
     "sum_r_net": 0.366,
     "net_inr": 166.4
    },
    "2022-01": {
     "trades": 14,
     "sum_r_net": -2.078,
     "net_inr": -2205.02
    },
    "2022-02": {
     "trades": 11,
     "sum_r_net": -1.731,
     "net_inr": -1850.38
    },
    "2022-03": {
     "trades": 4,
     "sum_r_net": 0.153,
     "net_inr": 248.66
    },
    "2022-04": {
     "trades": 5,
     "sum_r_net": -5.331,
     "net_inr": -5016.15
    },
    "2022-05": {
     "trades": 5,
     "sum_r_net": 3.692,
     "net_inr": 3407.66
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
     "sum_r_net": 1.395,
     "net_inr": 475.83
    },
    "2022-10": {
     "trades": 3,
     "sum_r_net": -0.246,
     "net_inr": -274.26
    },
    "2022-11": {
     "trades": 5,
     "sum_r_net": -4.072,
     "net_inr": -3766.08
    },
    "2022-12": {
     "trades": 10,
     "sum_r_net": -1.745,
     "net_inr": -1343.81
    },
    "2023-01": {
     "trades": 11,
     "sum_r_net": -5.684,
     "net_inr": -4813.29
    },
    "2023-02": {
     "trades": 8,
     "sum_r_net": -2.378,
     "net_inr": -2235.5
    },
    "2023-03": {
     "trades": 10,
     "sum_r_net": -0.026,
     "net_inr": -70.03
    },
    "2023-04": {
     "trades": 7,
     "sum_r_net": 0.95,
     "net_inr": 923.71
    },
    "2023-05": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2023-06": {
     "trades": 11,
     "sum_r_net": 17.279,
     "net_inr": 16759.36
    },
    "2023-07": {
     "trades": 10,
     "sum_r_net": 10.754,
     "net_inr": 10401.82
    },
    "2023-08": {
     "trades": 12,
     "sum_r_net": 3.413,
     "net_inr": 3272.81
    },
    "2023-09": {
     "trades": 8,
     "sum_r_net": 1.132,
     "net_inr": 1462.94
    },
    "2023-10": {
     "trades": 14,
     "sum_r_net": -2.486,
     "net_inr": -2432.01
    },
    "2023-11": {
     "trades": 5,
     "sum_r_net": -0.067,
     "net_inr": -68.51
    },
    "2023-12": {
     "trades": 12,
     "sum_r_net": 8.783,
     "net_inr": 8545.0
    },
    "2024-01": {
     "trades": 11,
     "sum_r_net": -0.97,
     "net_inr": -857.63
    },
    "2024-02": {
     "trades": 11,
     "sum_r_net": 4.575,
     "net_inr": 4450.46
    },
    "2024-03": {
     "trades": 11,
     "sum_r_net": 0.787,
     "net_inr": 688.51
    },
    "2024-04": {
     "trades": 7,
     "sum_r_net": -1.51,
     "net_inr": -1497.19
    },
    "2024-05": {
     "trades": 15,
     "sum_r_net": -3.312,
     "net_inr": -3501.4
    },
    "2024-06": {
     "trades": 11,
     "sum_r_net": -6.952,
     "net_inr": -6778.67
    },
    "2024-07": {
     "trades": 4,
     "sum_r_net": -3.491,
     "net_inr": -2498.68
    },
    "2024-08": {
     "trades": 7,
     "sum_r_net": 1.706,
     "net_inr": 1817.37
    },
    "2024-09": {
     "trades": 11,
     "sum_r_net": -2.118,
     "net_inr": -2758.9
    },
    "2024-10": {
     "trades": 12,
     "sum_r_net": -4.653,
     "net_inr": -5021.46
    },
    "2024-11": {
     "trades": 3,
     "sum_r_net": -2.827,
     "net_inr": -2603.9
    },
    "2024-12": {
     "trades": 8,
     "sum_r_net": -1.429,
     "net_inr": -1213.64
    },
    "2025-01": {
     "trades": 7,
     "sum_r_net": -0.388,
     "net_inr": -504.18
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
     "sum_r_net": -1.176,
     "net_inr": -1146.18
    },
    "2025-07": {
     "trades": 15,
     "sum_r_net": 6.585,
     "net_inr": 6371.33
    },
    "2025-08": {
     "trades": 6,
     "sum_r_net": 0.247,
     "net_inr": 591.3
    },
    "2025-09": {
     "trades": 9,
     "sum_r_net": 0.629,
     "net_inr": 725.66
    },
    "2025-10": {
     "trades": 8,
     "sum_r_net": 0.428,
     "net_inr": 336.5
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.1232,
  "lower": 0.0132,
  "upper": 0.2318,
  "p_le_0": 0.0342,
  "blocks": 56
 },
 "stress_costs": {
  "trades": 506,
  "win_rate": 0.4723,
  "avg_r": 0.1622,
  "avg_r_net": 0.0841,
  "sum_r_net": 42.58,
  "profit_factor": 1.211,
  "max_drawdown_r": 36.05,
  "net_inr": 42250.59,
  "costs_inr": 36916.86,
  "avg_hold_days": 25.0,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.6484
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.1783
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.2516
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.2681
   },
   "2024": {
    "trades": 110,
    "avg_r_net": -0.2441
   },
   "2025": {
    "trades": 48,
    "avg_r_net": 0.0764
   }
  }
 },
 "stress_slippage": {
  "trades": 506,
  "win_rate": 0.4802,
  "avg_r": 0.1465,
  "avg_r_net": 0.1077,
  "sum_r_net": 54.49,
  "profit_factor": 1.281,
  "max_drawdown_r": 33.54,
  "net_inr": 54653.01,
  "costs_inr": 18388.26,
  "avg_hold_days": 25.0,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.6674
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.2006
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.2245
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.2914
   },
   "2024": {
    "trades": 110,
    "avg_r_net": -0.2196
   },
   "2025": {
    "trades": 48,
    "avg_r_net": 0.1009
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 506,
  "win_rate": 0.4763,
  "avg_r": 0.1246,
  "avg_r_net": 0.086,
  "sum_r_net": 43.51,
  "profit_factor": 1.221,
  "max_drawdown_r": 35.14,
  "net_inr": 44077.14,
  "costs_inr": 18261.48,
  "avg_hold_days": 25.0,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.6443
   },
   "2021": {
    "trades": 119,
    "avg_r_net": 0.1813
   },
   "2022": {
    "trades": 69,
    "avg_r_net": -0.2432
   },
   "2023": {
    "trades": 110,
    "avg_r_net": 0.2631
   },
   "2024": {
    "trades": 110,
    "avg_r_net": -0.2375
   },
   "2025": {
    "trades": 48,
    "avg_r_net": 0.0767
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "winners_share=0.2",
   "2022": "base",
   "2023": "base",
   "2024": "base",
   "2025": "top=12"
  },
  "oos": {
   "trades": 465,
   "win_rate": 0.4624,
   "avg_r": 0.1018,
   "avg_r_net": 0.0622,
   "sum_r_net": 28.94,
   "profit_factor": 1.159,
   "max_drawdown_r": 31.9,
   "net_inr": 28667.92,
   "costs_inr": 17137.32,
   "avg_hold_days": 24.9,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 119,
     "avg_r_net": 0.1489
    },
    "2022": {
     "trades": 69,
     "avg_r_net": -0.2111
    },
    "2023": {
     "trades": 110,
     "avg_r_net": 0.3115
    },
    "2024": {
     "trades": 110,
     "avg_r_net": -0.2067
    },
    "2025": {
     "trades": 57,
     "avg_r_net": 0.2501
    }
   }
  },
  "base_by_year": {
   "2021": 0.2145,
   "2022": -0.2111,
   "2023": 0.3115,
   "2024": -0.2067,
   "2025": 0.1181
  }
 },
 "sensitivity": {
  "base": 0.1232,
  "top=8,winners_share=0.2": 0.1003,
  "top=8": 0.1193,
  "top=8,winners_share=0.4": 0.0794,
  "winners_share=0.2": 0.1009,
  "winners_share=0.4": 0.081,
  "top=12,winners_share=0.2": 0.0932,
  "top=12": 0.137,
  "top=12,winners_share=0.4": 0.0893
 },
 "pbo": {
  "pbo": 0.4048,
  "splits": 252,
  "median_logit": 0.8473
 },
 "halves": {
  "top100": 0.0253,
  "next100": 0.286
 },
 "top5_symbols": [
  "ADANIGREEN",
  "LAURUSLABS",
  "ADANIENT",
  "DIXON",
  "VBL"
 ],
 "suspect_windows": {
  "trades_dropped": 5,
  "their_avg_r_net": -0.6429,
  "avg_r_net_if_kept": 0.1157
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
