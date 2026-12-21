# mom2_residual@1: revision_validation stage

Experiment E00504, 2026-12-13. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0712 | yes |
| costs x2.0 | avg net R > 0 | 0.1373 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.1621 | yes |
| walk-forward out of sample | avg net R > 0 | 0.1009 | yes |
| positive years (base rules) | >= 3 of 5 | 4 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | reported only (protocol v22) | 0.6746 | yes |
| both universe halves | avg net R > 0 | {'top100': 0.1165, 'next100': 0.2445} | yes |
| without the 5 best stocks | avg net R > 0 | 0.1377 | yes |

```json
{
 "base": {
  "trades": 855,
  "win_rate": 0.5544,
  "avg_r": 0.2154,
  "avg_r_net": 0.1764,
  "sum_r_net": 150.81,
  "profit_factor": 1.636,
  "max_drawdown_r": 43.43,
  "net_inr": 145992.88,
  "costs_inr": 31200.54,
  "avg_hold_days": 32.5,
  "data_ended": 12,
  "by_year": {
   "2020": {
    "trades": 80,
    "avg_r_net": 0.6637
   },
   "2021": {
    "trades": 169,
    "avg_r_net": 0.2934
   },
   "2022": {
    "trades": 163,
    "avg_r_net": 0.0217
   },
   "2023": {
    "trades": 159,
    "avg_r_net": 0.2665
   },
   "2024": {
    "trades": 160,
    "avg_r_net": 0.0168
   },
   "2025": {
    "trades": 124,
    "avg_r_net": -0.0036
   }
  },
  "performance": {
   "trades": 855,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 1.192,
   "sortino": 2.236,
   "recovery_factor": 3.473,
   "worst_trade_r": -5.0945,
   "tail_loss_5pct_r": -2.0231,
   "worst_month_r": -15.261,
   "round_trips_per_year": 160.2,
   "turnover_inr_per_year": 3040064.0,
   "cost_to_gross_profit": 0.0808,
   "cost_to_total_gross": 0.1761,
   "exposure": 0.9995,
   "avg_open_positions": 14.676,
   "max_consecutive_losses": 12,
   "positive_months": 0.625,
   "monthly": {
    "2020-07": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2020-08": {
     "trades": 12,
     "sum_r_net": 7.356,
     "net_inr": 6844.9
    },
    "2020-09": {
     "trades": 12,
     "sum_r_net": 9.46,
     "net_inr": 9204.17
    },
    "2020-10": {
     "trades": 13,
     "sum_r_net": 5.354,
     "net_inr": 5219.23
    },
    "2020-11": {
     "trades": 15,
     "sum_r_net": -3.164,
     "net_inr": -3037.56
    },
    "2020-12": {
     "trades": 13,
     "sum_r_net": 22.968,
     "net_inr": 22018.75
    },
    "2021-01": {
     "trades": 15,
     "sum_r_net": 11.121,
     "net_inr": 10403.9
    },
    "2021-02": {
     "trades": 11,
     "sum_r_net": 4.117,
     "net_inr": 3889.61
    },
    "2021-03": {
     "trades": 15,
     "sum_r_net": 4.954,
     "net_inr": 4893.94
    },
    "2021-04": {
     "trades": 15,
     "sum_r_net": 3.607,
     "net_inr": 3096.58
    },
    "2021-05": {
     "trades": 15,
     "sum_r_net": 2.273,
     "net_inr": 1635.89
    },
    "2021-06": {
     "trades": 13,
     "sum_r_net": 6.265,
     "net_inr": 5865.39
    },
    "2021-07": {
     "trades": 13,
     "sum_r_net": 7.935,
     "net_inr": 7648.07
    },
    "2021-08": {
     "trades": 14,
     "sum_r_net": 5.952,
     "net_inr": 5870.98
    },
    "2021-09": {
     "trades": 14,
     "sum_r_net": -1.358,
     "net_inr": -1493.89
    },
    "2021-10": {
     "trades": 15,
     "sum_r_net": 0.429,
     "net_inr": 334.54
    },
    "2021-11": {
     "trades": 14,
     "sum_r_net": 3.355,
     "net_inr": 3191.77
    },
    "2021-12": {
     "trades": 15,
     "sum_r_net": 0.005,
     "net_inr": 188.57
    },
    "2022-01": {
     "trades": 15,
     "sum_r_net": 12.053,
     "net_inr": 11935.91
    },
    "2022-02": {
     "trades": 14,
     "sum_r_net": 3.84,
     "net_inr": 4282.72
    },
    "2022-03": {
     "trades": 13,
     "sum_r_net": -4.969,
     "net_inr": -4801.07
    },
    "2022-04": {
     "trades": 14,
     "sum_r_net": 4.739,
     "net_inr": 3797.71
    },
    "2022-05": {
     "trades": 14,
     "sum_r_net": -1.235,
     "net_inr": -739.23
    },
    "2022-06": {
     "trades": 14,
     "sum_r_net": -15.261,
     "net_inr": -14198.28
    },
    "2022-07": {
     "trades": 11,
     "sum_r_net": -2.854,
     "net_inr": -2838.07
    },
    "2022-08": {
     "trades": 15,
     "sum_r_net": 14.397,
     "net_inr": 13922.58
    },
    "2022-09": {
     "trades": 13,
     "sum_r_net": 3.676,
     "net_inr": 3555.06
    },
    "2022-10": {
     "trades": 14,
     "sum_r_net": -4.758,
     "net_inr": -4422.66
    },
    "2022-11": {
     "trades": 12,
     "sum_r_net": 7.078,
     "net_inr": 6921.37
    },
    "2022-12": {
     "trades": 15,
     "sum_r_net": 5.736,
     "net_inr": 5289.52
    },
    "2023-01": {
     "trades": 14,
     "sum_r_net": -6.86,
     "net_inr": -6261.87
    },
    "2023-02": {
     "trades": 12,
     "sum_r_net": -2.696,
     "net_inr": -2904.44
    },
    "2023-03": {
     "trades": 10,
     "sum_r_net": -4.661,
     "net_inr": -4392.78
    },
    "2023-04": {
     "trades": 12,
     "sum_r_net": -9.103,
     "net_inr": -8027.29
    },
    "2023-05": {
     "trades": 15,
     "sum_r_net": 11.483,
     "net_inr": 11255.5
    },
    "2023-06": {
     "trades": 14,
     "sum_r_net": 8.829,
     "net_inr": 8418.73
    },
    "2023-07": {
     "trades": 15,
     "sum_r_net": 9.586,
     "net_inr": 9008.15
    },
    "2023-08": {
     "trades": 14,
     "sum_r_net": 0.828,
     "net_inr": 766.84
    },
    "2023-09": {
     "trades": 12,
     "sum_r_net": 4.468,
     "net_inr": 4144.95
    },
    "2023-10": {
     "trades": 14,
     "sum_r_net": 1.127,
     "net_inr": 1117.75
    },
    "2023-11": {
     "trades": 13,
     "sum_r_net": 5.076,
     "net_inr": 4804.07
    },
    "2023-12": {
     "trades": 13,
     "sum_r_net": 12.05,
     "net_inr": 11615.08
    },
    "2024-01": {
     "trades": 13,
     "sum_r_net": 10.245,
     "net_inr": 9987.99
    },
    "2024-02": {
     "trades": 14,
     "sum_r_net": -1.508,
     "net_inr": -1483.15
    },
    "2024-03": {
     "trades": 14,
     "sum_r_net": -1.481,
     "net_inr": -1366.93
    },
    "2024-04": {
     "trades": 15,
     "sum_r_net": -0.018,
     "net_inr": 17.46
    },
    "2024-05": {
     "trades": 13,
     "sum_r_net": 10.714,
     "net_inr": 10538.19
    },
    "2024-06": {
     "trades": 13,
     "sum_r_net": -1.224,
     "net_inr": -1208.37
    },
    "2024-07": {
     "trades": 13,
     "sum_r_net": 9.073,
     "net_inr": 8777.4
    },
    "2024-08": {
     "trades": 14,
     "sum_r_net": 2.45,
     "net_inr": 2218.11
    },
    "2024-09": {
     "trades": 13,
     "sum_r_net": -1.72,
     "net_inr": -1625.01
    },
    "2024-10": {
     "trades": 13,
     "sum_r_net": -3.071,
     "net_inr": -2778.21
    },
    "2024-11": {
     "trades": 15,
     "sum_r_net": -6.857,
     "net_inr": -6671.85
    },
    "2024-12": {
     "trades": 11,
     "sum_r_net": -2.788,
     "net_inr": -2241.05
    },
    "2025-01": {
     "trades": 14,
     "sum_r_net": -5.749,
     "net_inr": -5057.4
    },
    "2025-02": {
     "trades": 15,
     "sum_r_net": -7.271,
     "net_inr": -6604.5
    },
    "2025-03": {
     "trades": 12,
     "sum_r_net": -14.062,
     "net_inr": -13381.59
    },
    "2025-04": {
     "trades": 14,
     "sum_r_net": 7.484,
     "net_inr": 7799.45
    },
    "2025-05": {
     "trades": 10,
     "sum_r_net": 4.882,
     "net_inr": 4467.42
    },
    "2025-06": {
     "trades": 12,
     "sum_r_net": 2.979,
     "net_inr": 2812.83
    },
    "2025-07": {
     "trades": 11,
     "sum_r_net": 2.799,
     "net_inr": 2485.11
    },
    "2025-08": {
     "trades": 14,
     "sum_r_net": -5.98,
     "net_inr": -5985.12
    },
    "2025-09": {
     "trades": 12,
     "sum_r_net": 3.658,
     "net_inr": 3141.9
    },
    "2025-10": {
     "trades": 24,
     "sum_r_net": 5.061,
     "net_inr": 4125.11
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.1764,
  "lower": 0.0712,
  "upper": 0.2812,
  "p_le_0": 0.0028,
  "blocks": 63
 },
 "stress_costs": {
  "trades": 855,
  "win_rate": 0.5368,
  "avg_r": 0.2154,
  "avg_r_net": 0.1373,
  "sum_r_net": 117.42,
  "profit_factor": 1.466,
  "max_drawdown_r": 47.08,
  "net_inr": 114792.34,
  "costs_inr": 62401.08,
  "avg_hold_days": 32.5,
  "data_ended": 12,
  "by_year": {
   "2020": {
    "trades": 80,
    "avg_r_net": 0.6245
   },
   "2021": {
    "trades": 169,
    "avg_r_net": 0.2542
   },
   "2022": {
    "trades": 163,
    "avg_r_net": -0.0173
   },
   "2023": {
    "trades": 159,
    "avg_r_net": 0.2275
   },
   "2024": {
    "trades": 160,
    "avg_r_net": -0.0222
   },
   "2025": {
    "trades": 124,
    "avg_r_net": -0.0428
   }
  }
 },
 "stress_slippage": {
  "trades": 855,
  "win_rate": 0.5485,
  "avg_r": 0.2011,
  "avg_r_net": 0.1621,
  "sum_r_net": 138.56,
  "profit_factor": 1.572,
  "max_drawdown_r": 44.7,
  "net_inr": 134642.11,
  "costs_inr": 31185.26,
  "avg_hold_days": 32.5,
  "data_ended": 12,
  "by_year": {
   "2020": {
    "trades": 80,
    "avg_r_net": 0.6482
   },
   "2021": {
    "trades": 169,
    "avg_r_net": 0.2788
   },
   "2022": {
    "trades": 163,
    "avg_r_net": 0.0076
   },
   "2023": {
    "trades": 159,
    "avg_r_net": 0.2522
   },
   "2024": {
    "trades": 160,
    "avg_r_net": 0.0027
   },
   "2025": {
    "trades": 124,
    "avg_r_net": -0.0177
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 855,
  "win_rate": 0.5392,
  "avg_r": 0.1807,
  "avg_r_net": 0.1417,
  "sum_r_net": 121.17,
  "profit_factor": 1.485,
  "max_drawdown_r": 46.51,
  "net_inr": 118533.07,
  "costs_inr": 31171.95,
  "avg_hold_days": 32.5,
  "data_ended": 12,
  "by_year": {
   "2020": {
    "trades": 80,
    "avg_r_net": 0.6271
   },
   "2021": {
    "trades": 169,
    "avg_r_net": 0.2584
   },
   "2022": {
    "trades": 163,
    "avg_r_net": -0.0126
   },
   "2023": {
    "trades": 159,
    "avg_r_net": 0.2316
   },
   "2024": {
    "trades": 160,
    "avg_r_net": -0.0173
   },
   "2025": {
    "trades": 124,
    "avg_r_net": -0.0377
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "regime_filter=True,top=10",
   "2022": "regime_filter=True,top=10",
   "2023": "regime_filter=True,top=10",
   "2024": "top=10",
   "2025": "top=20"
  },
  "oos": {
   "trades": 557,
   "win_rate": 0.526,
   "avg_r": 0.14,
   "avg_r_net": 0.1009,
   "sum_r_net": 56.19,
   "profit_factor": 1.34,
   "max_drawdown_r": 41.9,
   "net_inr": 54183.29,
   "costs_inr": 20177.76,
   "avg_hold_days": 31.9,
   "data_ended": 17,
   "by_year": {
    "2021": {
     "trades": 114,
     "avg_r_net": 0.2917
    },
    "2022": {
     "trades": 67,
     "avg_r_net": -0.0299
    },
    "2023": {
     "trades": 100,
     "avg_r_net": 0.0944
    },
    "2024": {
     "trades": 110,
     "avg_r_net": -0.0386
    },
    "2025": {
     "trades": 166,
     "avg_r_net": 0.1189
    }
   }
  },
  "base_by_year": {
   "2021": 0.2934,
   "2022": 0.0217,
   "2023": 0.2665,
   "2024": 0.0168,
   "2025": -0.0036
  },
  "eligible_training_trades": {
   "2021": {
    "base": 65,
    "top=10": 42,
    "top=10,weighting=inverse_vol": 42,
    "weighting=inverse_vol": 65,
    "top=20": 90,
    "top=20,weighting=inverse_vol": 90,
    "regime_filter=True,top=10": 35,
    "regime_filter=True,top=10,weighting=inverse_vol": 35,
    "regime_filter=True": 53,
    "regime_filter=True,weighting=inverse_vol": 53,
    "regime_filter=True,top=20": 73,
    "regime_filter=True,top=20,weighting=inverse_vol": 73
   },
   "2022": {
    "base": 234,
    "top=10": 156,
    "top=10,weighting=inverse_vol": 156,
    "weighting=inverse_vol": 234,
    "top=20": 302,
    "top=20,weighting=inverse_vol": 302,
    "regime_filter=True,top=10": 149,
    "regime_filter=True,top=10,weighting=inverse_vol": 149,
    "regime_filter=True": 222,
    "regime_filter=True,weighting=inverse_vol": 222,
    "regime_filter=True,top=20": 285,
    "regime_filter=True,top=20,weighting=inverse_vol": 285
   },
   "2023": {
    "base": 398,
    "top=10": 269,
    "top=10,weighting=inverse_vol": 269,
    "weighting=inverse_vol": 398,
    "top=20": 517,
    "top=20,weighting=inverse_vol": 517,
    "regime_filter=True,top=10": 217,
    "regime_filter=True,top=10,weighting=inverse_vol": 217,
    "regime_filter=True": 323,
    "regime_filter=True,weighting=inverse_vol": 323,
    "regime_filter=True,top=20": 418,
    "regime_filter=True,top=20,weighting=inverse_vol": 418
   },
   "2024": {
    "base": 556,
    "top=10": 377,
    "top=10,weighting=inverse_vol": 377,
    "weighting=inverse_vol": 556,
    "top=20": 725,
    "top=20,weighting=inverse_vol": 725,
    "regime_filter=True,top=10": 316,
    "regime_filter=True,top=10,weighting=inverse_vol": 316,
    "regime_filter=True": 468,
    "regime_filter=True,weighting=inverse_vol": 468,
    "regime_filter=True,top=20": 610,
    "regime_filter=True,top=20,weighting=inverse_vol": 610
   },
   "2025": {
    "base": 717,
    "top=10": 487,
    "top=10,weighting=inverse_vol": 487,
    "weighting=inverse_vol": 717,
    "top=20": 937,
    "top=20,weighting=inverse_vol": 937,
    "regime_filter=True,top=10": 426,
    "regime_filter=True,top=10,weighting=inverse_vol": 426,
    "regime_filter=True": 629,
    "regime_filter=True,weighting=inverse_vol": 629,
    "regime_filter=True,top=20": 822,
    "regime_filter=True,top=20,weighting=inverse_vol": 822
   }
  }
 },
 "sensitivity": {
  "base": 0.1764,
  "top=10": 0.1726,
  "top=10,weighting=inverse_vol": 0.1726,
  "weighting=inverse_vol": 0.1764,
  "top=20": 0.1961,
  "top=20,weighting=inverse_vol": 0.1961,
  "regime_filter=True,top=10": 0.1708,
  "regime_filter=True,top=10,weighting=inverse_vol": 0.1708,
  "regime_filter=True": 0.1812,
  "regime_filter=True,weighting=inverse_vol": 0.1812,
  "regime_filter=True,top=20": 0.196,
  "regime_filter=True,top=20,weighting=inverse_vol": 0.196
 },
 "pbo": {
  "pbo": 0.6746,
  "splits": 252,
  "median_logit": -0.9985,
  "single": 0.7063,
  "distribution": {
   "median": 0.6746,
   "share_le_030": 0.009,
   "min": 0.246,
   "max": 0.9325,
   "n": 117
  },
  "rule": "median over the evaluation set"
 },
 "halves": {
  "top100": 0.1165,
  "next100": 0.2445
 },
 "top5_symbols": [
  "RAMASTEEL",
  "TATAELXSI",
  "DEEPAKNTR",
  "ALKYLAMINE",
  "NAUKRI"
 ],
 "suspect_windows": {
  "trades_dropped": 13,
  "their_avg_r_net": -0.8446,
  "avg_r_net_if_kept": 0.1611
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 12 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
