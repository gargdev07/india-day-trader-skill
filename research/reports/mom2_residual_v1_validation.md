# mom2_residual@1: validation stage

Experiment E00345, 2026-11-20. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0303 | yes |
| costs x2.0 | avg net R > 0 | 0.0897 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.1145 | yes |
| walk-forward out of sample | avg net R > 0 | 0.0254 | yes |
| positive years (base rules) | >= 3 of 5 | 3 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | reported only (protocol v22) | 0.5 | yes |
| both universe halves | avg net R > 0 | {'top100': 0.0847, 'next100': 0.1786} | yes |
| without the 5 best stocks | avg net R > 0 | 0.0917 | yes |

```json
{
 "base": {
  "trades": 855,
  "win_rate": 0.5322,
  "avg_r": 0.1677,
  "avg_r_net": 0.1288,
  "sum_r_net": 110.09,
  "profit_factor": 1.451,
  "max_drawdown_r": 37.95,
  "net_inr": 106536.41,
  "costs_inr": 31156.81,
  "avg_hold_days": 31.0,
  "data_ended": 12,
  "by_year": {
   "2020": {
    "trades": 80,
    "avg_r_net": 0.6042
   },
   "2021": {
    "trades": 169,
    "avg_r_net": 0.1838
   },
   "2022": {
    "trades": 163,
    "avg_r_net": -0.052
   },
   "2023": {
    "trades": 159,
    "avg_r_net": 0.2482
   },
   "2024": {
    "trades": 160,
    "avg_r_net": 0.0065
   },
   "2025": {
    "trades": 124,
    "avg_r_net": -0.0108
   }
  },
  "performance": {
   "trades": 855,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 0.931,
   "sortino": 1.707,
   "recovery_factor": 2.901,
   "worst_trade_r": -4.9264,
   "tail_loss_5pct_r": -1.9675,
   "worst_month_r": -12.937,
   "round_trips_per_year": 160.2,
   "turnover_inr_per_year": 3032244.0,
   "cost_to_gross_profit": 0.0883,
   "cost_to_total_gross": 0.2263,
   "exposure": 0.9913,
   "avg_open_positions": 14.045,
   "max_consecutive_losses": 12,
   "positive_months": 0.6094,
   "monthly": {
    "2020-07": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2020-08": {
     "trades": 12,
     "sum_r_net": 6.725,
     "net_inr": 6276.27
    },
    "2020-09": {
     "trades": 12,
     "sum_r_net": 6.606,
     "net_inr": 6383.24
    },
    "2020-10": {
     "trades": 13,
     "sum_r_net": 5.14,
     "net_inr": 5011.15
    },
    "2020-11": {
     "trades": 15,
     "sum_r_net": -3.648,
     "net_inr": -3530.03
    },
    "2020-12": {
     "trades": 13,
     "sum_r_net": 23.671,
     "net_inr": 22627.56
    },
    "2021-01": {
     "trades": 15,
     "sum_r_net": 9.843,
     "net_inr": 9211.87
    },
    "2021-02": {
     "trades": 11,
     "sum_r_net": -0.815,
     "net_inr": -881.28
    },
    "2021-03": {
     "trades": 15,
     "sum_r_net": 3.129,
     "net_inr": 3218.81
    },
    "2021-04": {
     "trades": 15,
     "sum_r_net": 3.982,
     "net_inr": 3465.86
    },
    "2021-05": {
     "trades": 15,
     "sum_r_net": 0.81,
     "net_inr": 300.88
    },
    "2021-06": {
     "trades": 13,
     "sum_r_net": 7.261,
     "net_inr": 6691.66
    },
    "2021-07": {
     "trades": 13,
     "sum_r_net": 6.726,
     "net_inr": 6570.99
    },
    "2021-08": {
     "trades": 14,
     "sum_r_net": 4.156,
     "net_inr": 4116.99
    },
    "2021-09": {
     "trades": 14,
     "sum_r_net": -2.205,
     "net_inr": -2266.9
    },
    "2021-10": {
     "trades": 15,
     "sum_r_net": -2.86,
     "net_inr": -2904.62
    },
    "2021-11": {
     "trades": 14,
     "sum_r_net": 1.419,
     "net_inr": 1423.85
    },
    "2021-12": {
     "trades": 15,
     "sum_r_net": 0.249,
     "net_inr": 437.77
    },
    "2022-01": {
     "trades": 15,
     "sum_r_net": 9.21,
     "net_inr": 9125.63
    },
    "2022-02": {
     "trades": 14,
     "sum_r_net": 2.556,
     "net_inr": 3135.55
    },
    "2022-03": {
     "trades": 13,
     "sum_r_net": -6.228,
     "net_inr": -5941.58
    },
    "2022-04": {
     "trades": 14,
     "sum_r_net": 0.734,
     "net_inr": -101.45
    },
    "2022-05": {
     "trades": 14,
     "sum_r_net": -0.83,
     "net_inr": -465.23
    },
    "2022-06": {
     "trades": 14,
     "sum_r_net": -12.937,
     "net_inr": -12059.02
    },
    "2022-07": {
     "trades": 11,
     "sum_r_net": -4.341,
     "net_inr": -4212.74
    },
    "2022-08": {
     "trades": 15,
     "sum_r_net": 11.461,
     "net_inr": 11103.46
    },
    "2022-09": {
     "trades": 13,
     "sum_r_net": 0.305,
     "net_inr": 255.57
    },
    "2022-10": {
     "trades": 14,
     "sum_r_net": -5.039,
     "net_inr": -4747.39
    },
    "2022-11": {
     "trades": 12,
     "sum_r_net": 5.491,
     "net_inr": 5442.17
    },
    "2022-12": {
     "trades": 15,
     "sum_r_net": 6.871,
     "net_inr": 6348.48
    },
    "2023-01": {
     "trades": 14,
     "sum_r_net": -6.514,
     "net_inr": -5940.43
    },
    "2023-02": {
     "trades": 12,
     "sum_r_net": 2.284,
     "net_inr": 1935.82
    },
    "2023-03": {
     "trades": 10,
     "sum_r_net": -7.181,
     "net_inr": -6824.4
    },
    "2023-04": {
     "trades": 12,
     "sum_r_net": -8.979,
     "net_inr": -7994.5
    },
    "2023-05": {
     "trades": 15,
     "sum_r_net": 11.013,
     "net_inr": 10799.78
    },
    "2023-06": {
     "trades": 14,
     "sum_r_net": 8.643,
     "net_inr": 8173.5
    },
    "2023-07": {
     "trades": 15,
     "sum_r_net": 8.829,
     "net_inr": 8263.58
    },
    "2023-08": {
     "trades": 14,
     "sum_r_net": -0.182,
     "net_inr": -203.3
    },
    "2023-09": {
     "trades": 12,
     "sum_r_net": 3.114,
     "net_inr": 2965.21
    },
    "2023-10": {
     "trades": 14,
     "sum_r_net": 1.885,
     "net_inr": 1853.14
    },
    "2023-11": {
     "trades": 13,
     "sum_r_net": 3.285,
     "net_inr": 3082.15
    },
    "2023-12": {
     "trades": 13,
     "sum_r_net": 10.42,
     "net_inr": 10096.2
    },
    "2024-01": {
     "trades": 13,
     "sum_r_net": 9.963,
     "net_inr": 9672.23
    },
    "2024-02": {
     "trades": 14,
     "sum_r_net": -0.471,
     "net_inr": -469.44
    },
    "2024-03": {
     "trades": 14,
     "sum_r_net": -2.631,
     "net_inr": -2465.48
    },
    "2024-04": {
     "trades": 15,
     "sum_r_net": -2.341,
     "net_inr": -2253.82
    },
    "2024-05": {
     "trades": 13,
     "sum_r_net": 8.854,
     "net_inr": 8726.35
    },
    "2024-06": {
     "trades": 13,
     "sum_r_net": 0.323,
     "net_inr": 91.66
    },
    "2024-07": {
     "trades": 13,
     "sum_r_net": 6.962,
     "net_inr": 6787.48
    },
    "2024-08": {
     "trades": 14,
     "sum_r_net": 5.74,
     "net_inr": 5359.15
    },
    "2024-09": {
     "trades": 13,
     "sum_r_net": -1.129,
     "net_inr": -1130.77
    },
    "2024-10": {
     "trades": 13,
     "sum_r_net": -0.696,
     "net_inr": -489.5
    },
    "2024-11": {
     "trades": 15,
     "sum_r_net": -7.738,
     "net_inr": -7549.38
    },
    "2024-12": {
     "trades": 11,
     "sum_r_net": -3.136,
     "net_inr": -2553.07
    },
    "2025-01": {
     "trades": 14,
     "sum_r_net": -6.329,
     "net_inr": -5537.6
    },
    "2025-02": {
     "trades": 15,
     "sum_r_net": -5.873,
     "net_inr": -5279.93
    },
    "2025-03": {
     "trades": 12,
     "sum_r_net": -11.913,
     "net_inr": -11315.0
    },
    "2025-04": {
     "trades": 14,
     "sum_r_net": 7.338,
     "net_inr": 7673.68
    },
    "2025-05": {
     "trades": 10,
     "sum_r_net": 4.418,
     "net_inr": 4011.88
    },
    "2025-06": {
     "trades": 12,
     "sum_r_net": 2.611,
     "net_inr": 2416.04
    },
    "2025-07": {
     "trades": 11,
     "sum_r_net": 2.33,
     "net_inr": 2077.44
    },
    "2025-08": {
     "trades": 14,
     "sum_r_net": -5.185,
     "net_inr": -5232.1
    },
    "2025-09": {
     "trades": 12,
     "sum_r_net": 1.375,
     "net_inr": 1059.16
    },
    "2025-10": {
     "trades": 24,
     "sum_r_net": 3.556,
     "net_inr": 2693.16
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.1288,
  "lower": 0.0303,
  "upper": 0.224,
  "p_le_0": 0.0128,
  "blocks": 63
 },
 "stress_costs": {
  "trades": 855,
  "win_rate": 0.517,
  "avg_r": 0.1677,
  "avg_r_net": 0.0897,
  "sum_r_net": 76.74,
  "profit_factor": 1.296,
  "max_drawdown_r": 41.47,
  "net_inr": 75379.6,
  "costs_inr": 62313.62,
  "avg_hold_days": 31.0,
  "data_ended": 12,
  "by_year": {
   "2020": {
    "trades": 80,
    "avg_r_net": 0.565
   },
   "2021": {
    "trades": 169,
    "avg_r_net": 0.1447
   },
   "2022": {
    "trades": 163,
    "avg_r_net": -0.0909
   },
   "2023": {
    "trades": 159,
    "avg_r_net": 0.2093
   },
   "2024": {
    "trades": 160,
    "avg_r_net": -0.0325
   },
   "2025": {
    "trades": 124,
    "avg_r_net": -0.05
   }
  }
 },
 "stress_slippage": {
  "trades": 855,
  "win_rate": 0.5251,
  "avg_r": 0.1535,
  "avg_r_net": 0.1145,
  "sum_r_net": 97.88,
  "profit_factor": 1.393,
  "max_drawdown_r": 39.16,
  "net_inr": 95207.26,
  "costs_inr": 31141.51,
  "avg_hold_days": 31.0,
  "data_ended": 12,
  "by_year": {
   "2020": {
    "trades": 80,
    "avg_r_net": 0.5888
   },
   "2021": {
    "trades": 169,
    "avg_r_net": 0.1695
   },
   "2022": {
    "trades": 163,
    "avg_r_net": -0.0661
   },
   "2023": {
    "trades": 159,
    "avg_r_net": 0.2339
   },
   "2024": {
    "trades": 160,
    "avg_r_net": -0.0076
   },
   "2025": {
    "trades": 124,
    "avg_r_net": -0.0248
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 855,
  "win_rate": 0.517,
  "avg_r": 0.1332,
  "avg_r_net": 0.0943,
  "sum_r_net": 80.6,
  "profit_factor": 1.314,
  "max_drawdown_r": 40.9,
  "net_inr": 79203.9,
  "costs_inr": 31128.54,
  "avg_hold_days": 31.0,
  "data_ended": 12,
  "by_year": {
   "2020": {
    "trades": 80,
    "avg_r_net": 0.5679
   },
   "2021": {
    "trades": 169,
    "avg_r_net": 0.1491
   },
   "2022": {
    "trades": 163,
    "avg_r_net": -0.0859
   },
   "2023": {
    "trades": 159,
    "avg_r_net": 0.2135
   },
   "2024": {
    "trades": 160,
    "avg_r_net": -0.0276
   },
   "2025": {
    "trades": 124,
    "avg_r_net": -0.0449
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "regime_filter=True,top=10",
   "2022": "top=20",
   "2023": "regime_filter=True,top=10",
   "2024": "top=20",
   "2025": "top=20"
  },
  "oos": {
   "trades": 805,
   "win_rate": 0.4969,
   "avg_r": 0.0644,
   "avg_r_net": 0.0254,
   "sum_r_net": 20.47,
   "profit_factor": 1.076,
   "max_drawdown_r": 51.59,
   "net_inr": 20485.9,
   "costs_inr": 29155.83,
   "avg_hold_days": 31.4,
   "data_ended": 17,
   "by_year": {
    "2021": {
     "trades": 114,
     "avg_r_net": 0.1668
    },
    "2022": {
     "trades": 214,
     "avg_r_net": -0.1066
    },
    "2023": {
     "trades": 100,
     "avg_r_net": 0.0867
    },
    "2024": {
     "trades": 211,
     "avg_r_net": -0.013
    },
    "2025": {
     "trades": 166,
     "avg_r_net": 0.1104
    }
   }
  },
  "base_by_year": {
   "2021": 0.1838,
   "2022": -0.052,
   "2023": 0.2482,
   "2024": 0.0065,
   "2025": -0.0108
  }
 },
 "sensitivity": {
  "base": 0.1288,
  "top=10": 0.1252,
  "top=10,weighting=inverse_vol": 0.1252,
  "weighting=inverse_vol": 0.1288,
  "top=20": 0.1536,
  "top=20,weighting=inverse_vol": 0.1536,
  "regime_filter=True,top=10": 0.1236,
  "regime_filter=True,top=10,weighting=inverse_vol": 0.1236,
  "regime_filter=True": 0.132,
  "regime_filter=True,weighting=inverse_vol": 0.132,
  "regime_filter=True,top=20": 0.1544,
  "regime_filter=True,top=20,weighting=inverse_vol": 0.1544
 },
 "pbo": {
  "pbo": 0.5,
  "splits": 252,
  "median_logit": 0.3102,
  "single": 0.5,
  "distribution": {
   "median": 0.5,
   "share_le_030": 0.111,
   "min": 0.1587,
   "max": 0.9048,
   "n": 117
  },
  "rule": "median over the evaluation set"
 },
 "halves": {
  "top100": 0.0847,
  "next100": 0.1786
 },
 "top5_symbols": [
  "RAMASTEEL",
  "TATAELXSI",
  "DEEPAKNTR",
  "GPIL",
  "ALKYLAMINE"
 ],
 "suspect_windows": {
  "trades_dropped": 13,
  "their_avg_r_net": -0.8983,
  "avg_r_net_if_kept": 0.1134
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 12 variants were run for this strategy (the trials PBO accounts for).
