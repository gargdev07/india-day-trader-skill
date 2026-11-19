# mom2_high52@1: validation stage

Experiment E00343, 2026-11-19. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0951 | yes |
| costs x2.0 | avg net R > 0 | 0.1933 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.2182 | yes |
| walk-forward out of sample | avg net R > 0 | 0.1389 | yes |
| positive years (base rules) | >= 3 of 5 | 4 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | reported only (protocol v22) | 0.8929 | yes |
| both universe halves | avg net R > 0 | {'top100': 0.2372, 'next100': 0.2273} | yes |
| without the 5 best stocks | avg net R > 0 | 0.1649 | yes |

```json
{
 "base": {
  "trades": 708,
  "win_rate": 0.5127,
  "avg_r": 0.2718,
  "avg_r_net": 0.2325,
  "sum_r_net": 164.64,
  "profit_factor": 1.723,
  "max_drawdown_r": 38.69,
  "net_inr": 160086.25,
  "costs_inr": 25811.91,
  "avg_hold_days": 38.4,
  "data_ended": 16,
  "by_year": {
   "2020": {
    "trades": 72,
    "avg_r_net": 0.8817
   },
   "2021": {
    "trades": 152,
    "avg_r_net": 0.3568
   },
   "2022": {
    "trades": 120,
    "avg_r_net": -0.0165
   },
   "2023": {
    "trades": 133,
    "avg_r_net": 0.2837
   },
   "2024": {
    "trades": 146,
    "avg_r_net": 0.0421
   },
   "2025": {
    "trades": 85,
    "avg_r_net": 0.0592
   }
  },
  "performance": {
   "trades": 708,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 1.157,
   "sortino": 2.418,
   "recovery_factor": 4.256,
   "worst_trade_r": -3.5872,
   "tail_loss_5pct_r": -1.8695,
   "worst_month_r": -13.927,
   "round_trips_per_year": 132.7,
   "turnover_inr_per_year": 2513622.0,
   "cost_to_gross_profit": 0.0671,
   "cost_to_total_gross": 0.1388,
   "exposure": 0.9995,
   "avg_open_positions": 14.3,
   "max_consecutive_losses": 16,
   "positive_months": 0.6094,
   "monthly": {
    "2020-07": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2020-08": {
     "trades": 11,
     "sum_r_net": 16.094,
     "net_inr": 15527.56
    },
    "2020-09": {
     "trades": 11,
     "sum_r_net": -3.158,
     "net_inr": -3139.64
    },
    "2020-10": {
     "trades": 12,
     "sum_r_net": 13.616,
     "net_inr": 13029.9
    },
    "2020-11": {
     "trades": 10,
     "sum_r_net": -3.439,
     "net_inr": -3535.42
    },
    "2020-12": {
     "trades": 13,
     "sum_r_net": 28.991,
     "net_inr": 28225.84
    },
    "2021-01": {
     "trades": 14,
     "sum_r_net": 9.323,
     "net_inr": 9130.75
    },
    "2021-02": {
     "trades": 14,
     "sum_r_net": -1.387,
     "net_inr": -1280.83
    },
    "2021-03": {
     "trades": 13,
     "sum_r_net": 13.876,
     "net_inr": 13606.11
    },
    "2021-04": {
     "trades": 10,
     "sum_r_net": -1.317,
     "net_inr": -1339.22
    },
    "2021-05": {
     "trades": 13,
     "sum_r_net": 13.279,
     "net_inr": 13195.82
    },
    "2021-06": {
     "trades": 10,
     "sum_r_net": 5.941,
     "net_inr": 5836.2
    },
    "2021-07": {
     "trades": 11,
     "sum_r_net": 14.291,
     "net_inr": 13760.13
    },
    "2021-08": {
     "trades": 13,
     "sum_r_net": 9.834,
     "net_inr": 9095.0
    },
    "2021-09": {
     "trades": 14,
     "sum_r_net": 4.532,
     "net_inr": 3165.83
    },
    "2021-10": {
     "trades": 13,
     "sum_r_net": -0.458,
     "net_inr": 251.86
    },
    "2021-11": {
     "trades": 12,
     "sum_r_net": 6.056,
     "net_inr": 5622.25
    },
    "2021-12": {
     "trades": 15,
     "sum_r_net": -9.073,
     "net_inr": -8201.39
    },
    "2022-01": {
     "trades": 11,
     "sum_r_net": 2.239,
     "net_inr": 2427.9
    },
    "2022-02": {
     "trades": 11,
     "sum_r_net": -10.161,
     "net_inr": -8931.21
    },
    "2022-03": {
     "trades": 10,
     "sum_r_net": -9.943,
     "net_inr": -9606.79
    },
    "2022-04": {
     "trades": 12,
     "sum_r_net": -1.291,
     "net_inr": -1279.29
    },
    "2022-05": {
     "trades": 11,
     "sum_r_net": 0.773,
     "net_inr": 779.08
    },
    "2022-06": {
     "trades": 7,
     "sum_r_net": -3.13,
     "net_inr": -3171.62
    },
    "2022-07": {
     "trades": 9,
     "sum_r_net": -8.098,
     "net_inr": -7887.51
    },
    "2022-08": {
     "trades": 10,
     "sum_r_net": 9.543,
     "net_inr": 9158.9
    },
    "2022-09": {
     "trades": 8,
     "sum_r_net": 9.372,
     "net_inr": 9104.04
    },
    "2022-10": {
     "trades": 11,
     "sum_r_net": 2.469,
     "net_inr": 2490.9
    },
    "2022-11": {
     "trades": 8,
     "sum_r_net": 2.048,
     "net_inr": 2055.37
    },
    "2022-12": {
     "trades": 13,
     "sum_r_net": 6.312,
     "net_inr": 5910.0
    },
    "2023-01": {
     "trades": 10,
     "sum_r_net": -1.539,
     "net_inr": -1408.66
    },
    "2023-02": {
     "trades": 11,
     "sum_r_net": -4.964,
     "net_inr": -4869.18
    },
    "2023-03": {
     "trades": 9,
     "sum_r_net": -2.973,
     "net_inr": -2805.81
    },
    "2023-04": {
     "trades": 10,
     "sum_r_net": 0.527,
     "net_inr": 523.96
    },
    "2023-05": {
     "trades": 7,
     "sum_r_net": 1.651,
     "net_inr": 1563.78
    },
    "2023-06": {
     "trades": 11,
     "sum_r_net": 9.004,
     "net_inr": 8893.6
    },
    "2023-07": {
     "trades": 11,
     "sum_r_net": 9.934,
     "net_inr": 9513.25
    },
    "2023-08": {
     "trades": 14,
     "sum_r_net": 1.603,
     "net_inr": 1367.09
    },
    "2023-09": {
     "trades": 9,
     "sum_r_net": 4.08,
     "net_inr": 3989.94
    },
    "2023-10": {
     "trades": 12,
     "sum_r_net": 5.678,
     "net_inr": 5414.61
    },
    "2023-11": {
     "trades": 14,
     "sum_r_net": -9.666,
     "net_inr": -8996.2
    },
    "2023-12": {
     "trades": 14,
     "sum_r_net": 17.564,
     "net_inr": 16392.61
    },
    "2024-01": {
     "trades": 12,
     "sum_r_net": 2.834,
     "net_inr": 2394.69
    },
    "2024-02": {
     "trades": 14,
     "sum_r_net": 2.811,
     "net_inr": 2493.32
    },
    "2024-03": {
     "trades": 15,
     "sum_r_net": 3.102,
     "net_inr": 2948.71
    },
    "2024-04": {
     "trades": 10,
     "sum_r_net": -1.615,
     "net_inr": -1648.77
    },
    "2024-05": {
     "trades": 15,
     "sum_r_net": 1.143,
     "net_inr": 1085.72
    },
    "2024-06": {
     "trades": 10,
     "sum_r_net": 2.714,
     "net_inr": 1840.71
    },
    "2024-07": {
     "trades": 10,
     "sum_r_net": 1.814,
     "net_inr": 1761.37
    },
    "2024-08": {
     "trades": 15,
     "sum_r_net": 6.776,
     "net_inr": 6453.42
    },
    "2024-09": {
     "trades": 12,
     "sum_r_net": 5.751,
     "net_inr": 5282.81
    },
    "2024-10": {
     "trades": 11,
     "sum_r_net": -0.177,
     "net_inr": -334.51
    },
    "2024-11": {
     "trades": 13,
     "sum_r_net": -8.455,
     "net_inr": -7572.35
    },
    "2024-12": {
     "trades": 10,
     "sum_r_net": -4.502,
     "net_inr": -3913.73
    },
    "2025-01": {
     "trades": 8,
     "sum_r_net": 4.545,
     "net_inr": 4112.02
    },
    "2025-02": {
     "trades": 11,
     "sum_r_net": -13.927,
     "net_inr": -11465.9
    },
    "2025-03": {
     "trades": 7,
     "sum_r_net": -8.0,
     "net_inr": -7625.31
    },
    "2025-04": {
     "trades": 3,
     "sum_r_net": -0.235,
     "net_inr": -359.16
    },
    "2025-05": {
     "trades": 8,
     "sum_r_net": 0.78,
     "net_inr": 702.18
    },
    "2025-06": {
     "trades": 9,
     "sum_r_net": 1.555,
     "net_inr": 1298.19
    },
    "2025-07": {
     "trades": 7,
     "sum_r_net": 6.726,
     "net_inr": 6510.09
    },
    "2025-08": {
     "trades": 11,
     "sum_r_net": -0.553,
     "net_inr": -609.84
    },
    "2025-09": {
     "trades": 11,
     "sum_r_net": -0.365,
     "net_inr": 67.07
    },
    "2025-10": {
     "trades": 24,
     "sum_r_net": 13.881,
     "net_inr": 13086.01
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.2325,
  "lower": 0.0951,
  "upper": 0.3715,
  "p_le_0": 0.001,
  "blocks": 63
 },
 "stress_costs": {
  "trades": 708,
  "win_rate": 0.4944,
  "avg_r": 0.2718,
  "avg_r_net": 0.1933,
  "sum_r_net": 136.86,
  "profit_factor": 1.568,
  "max_drawdown_r": 41.99,
  "net_inr": 134274.34,
  "costs_inr": 51623.82,
  "avg_hold_days": 38.4,
  "data_ended": 16,
  "by_year": {
   "2020": {
    "trades": 72,
    "avg_r_net": 0.8424
   },
   "2021": {
    "trades": 152,
    "avg_r_net": 0.3173
   },
   "2022": {
    "trades": 120,
    "avg_r_net": -0.0552
   },
   "2023": {
    "trades": 133,
    "avg_r_net": 0.2446
   },
   "2024": {
    "trades": 146,
    "avg_r_net": 0.0027
   },
   "2025": {
    "trades": 85,
    "avg_r_net": 0.0197
   }
  }
 },
 "stress_slippage": {
  "trades": 708,
  "win_rate": 0.5071,
  "avg_r": 0.2574,
  "avg_r_net": 0.2182,
  "sum_r_net": 154.51,
  "profit_factor": 1.666,
  "max_drawdown_r": 39.81,
  "net_inr": 150756.66,
  "costs_inr": 25799.12,
  "avg_hold_days": 38.4,
  "data_ended": 16,
  "by_year": {
   "2020": {
    "trades": 72,
    "avg_r_net": 0.8666
   },
   "2021": {
    "trades": 152,
    "avg_r_net": 0.3424
   },
   "2022": {
    "trades": 120,
    "avg_r_net": -0.0306
   },
   "2023": {
    "trades": 133,
    "avg_r_net": 0.2693
   },
   "2024": {
    "trades": 146,
    "avg_r_net": 0.028
   },
   "2025": {
    "trades": 85,
    "avg_r_net": 0.0452
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 708,
  "win_rate": 0.4986,
  "avg_r": 0.2369,
  "avg_r_net": 0.1978,
  "sum_r_net": 140.02,
  "profit_factor": 1.587,
  "max_drawdown_r": 41.48,
  "net_inr": 137457.49,
  "costs_inr": 25787.66,
  "avg_hold_days": 38.4,
  "data_ended": 16,
  "by_year": {
   "2020": {
    "trades": 72,
    "avg_r_net": 0.8451
   },
   "2021": {
    "trades": 152,
    "avg_r_net": 0.3216
   },
   "2022": {
    "trades": 120,
    "avg_r_net": -0.0507
   },
   "2023": {
    "trades": 133,
    "avg_r_net": 0.2487
   },
   "2024": {
    "trades": 146,
    "avg_r_net": 0.0079
   },
   "2025": {
    "trades": 85,
    "avg_r_net": 0.025
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "top=20",
   "2022": "top=20",
   "2023": "base",
   "2024": "base",
   "2025": "top=20"
  },
  "oos": {
   "trades": 728,
   "win_rate": 0.4863,
   "avg_r": 0.1781,
   "avg_r_net": 0.1389,
   "sum_r_net": 101.14,
   "profit_factor": 1.38,
   "max_drawdown_r": 63.94,
   "net_inr": 101980.1,
   "costs_inr": 26416.63,
   "avg_hold_days": 39.9,
   "data_ended": 20,
   "by_year": {
    "2021": {
     "trades": 194,
     "avg_r_net": 0.3387
    },
    "2022": {
     "trades": 146,
     "avg_r_net": -0.1173
    },
    "2023": {
     "trades": 133,
     "avg_r_net": 0.2837
    },
    "2024": {
     "trades": 146,
     "avg_r_net": 0.0421
    },
    "2025": {
     "trades": 109,
     "avg_r_net": 0.0797
    }
   }
  },
  "base_by_year": {
   "2021": 0.3568,
   "2022": -0.0165,
   "2023": 0.2837,
   "2024": 0.0421,
   "2025": 0.0592
  }
 },
 "sensitivity": {
  "base": 0.2325,
  "top=10": 0.2258,
  "top=10,weighting=inverse_vol": 0.2258,
  "weighting=inverse_vol": 0.2325,
  "top=20": 0.2419,
  "top=20,weighting=inverse_vol": 0.2419,
  "regime_filter=True,top=10": 0.241,
  "regime_filter=True,top=10,weighting=inverse_vol": 0.241,
  "regime_filter=True": 0.2239,
  "regime_filter=True,weighting=inverse_vol": 0.2239,
  "regime_filter=True,top=20": 0.24,
  "regime_filter=True,top=20,weighting=inverse_vol": 0.24
 },
 "pbo": {
  "pbo": 0.8929,
  "splits": 252,
  "median_logit": -0.9985,
  "single": 0.9683,
  "distribution": {
   "median": 0.8929,
   "share_le_030": 0.0,
   "min": 0.496,
   "max": 0.9881,
   "n": 117
  },
  "rule": "median over the evaluation set"
 },
 "halves": {
  "top100": 0.2372,
  "next100": 0.2273
 },
 "top5_symbols": [
  "ADANIENT",
  "ADANIGREEN",
  "ATGL",
  "DIXON",
  "COFORGE"
 ],
 "suspect_windows": {
  "trades_dropped": 2,
  "their_avg_r_net": -0.7608,
  "avg_r_net_if_kept": 0.2297
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 12 variants were run for this strategy (the trials PBO accounts for).
