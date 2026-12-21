# oversold_bounce@2: revision_validation stage

Experiment E00459, 2026-12-12. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | -0.0179 | **no** |
| costs x2.0 | avg net R > 0 | -0.0161 | **no** |
| slippage 10.0 bps | avg net R > 0 | 0.0156 | yes |
| walk-forward out of sample | avg net R > 0 | 0.035 | yes |
| positive years (base rules) | >= 3 of 5 | 3 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | None | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.0153, 'next100': 0.073} | yes |
| without the 5 best stocks | avg net R > 0 | 0.0313 | yes |

```json
{
 "base": {
  "trades": 2419,
  "win_rate": 0.5209,
  "avg_r": 0.1054,
  "avg_r_net": 0.0446,
  "sum_r_net": 108.0,
  "profit_factor": 1.137,
  "max_drawdown_r": 76.73,
  "net_inr": 110853.46,
  "costs_inr": 142366.75,
  "avg_hold_days": 5.2,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 88,
    "avg_r_net": 0.3009
   },
   "2021": {
    "trades": 302,
    "avg_r_net": -0.0082
   },
   "2022": {
    "trades": 670,
    "avg_r_net": 0.0577
   },
   "2023": {
    "trades": 383,
    "avg_r_net": 0.0812
   },
   "2024": {
    "trades": 457,
    "avg_r_net": -0.0542
   },
   "2025": {
    "trades": 519,
    "avg_r_net": 0.0752
   }
  },
  "performance": {
   "trades": 2419,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 0.494,
   "sortino": 0.919,
   "recovery_factor": 1.408,
   "worst_trade_r": -2.1525,
   "tail_loss_5pct_r": -1.1839,
   "worst_month_r": -24.177,
   "round_trips_per_year": 453.3,
   "turnover_inr_per_year": 18163857.0,
   "cost_to_gross_profit": 0.1501,
   "cost_to_total_gross": 0.5622,
   "exposure": 0.7819,
   "avg_open_positions": 7.746,
   "max_consecutive_losses": 28,
   "positive_months": 0.5469,
   "monthly": {
    "2020-07": {
     "trades": 3,
     "sum_r_net": -1.767,
     "net_inr": -1754.52
    },
    "2020-08": {
     "trades": 4,
     "sum_r_net": 3.067,
     "net_inr": 3064.62
    },
    "2020-09": {
     "trades": 15,
     "sum_r_net": 5.673,
     "net_inr": 5473.28
    },
    "2020-10": {
     "trades": 47,
     "sum_r_net": 13.43,
     "net_inr": 13177.44
    },
    "2020-11": {
     "trades": 15,
     "sum_r_net": 4.68,
     "net_inr": 4579.27
    },
    "2020-12": {
     "trades": 4,
     "sum_r_net": 1.397,
     "net_inr": 1404.85
    },
    "2021-01": {
     "trades": 1,
     "sum_r_net": -1.042,
     "net_inr": -957.87
    },
    "2021-02": {
     "trades": 11,
     "sum_r_net": 7.222,
     "net_inr": 6907.41
    },
    "2021-03": {
     "trades": 15,
     "sum_r_net": 1.514,
     "net_inr": 1346.66
    },
    "2021-04": {
     "trades": 29,
     "sum_r_net": -2.208,
     "net_inr": -1768.21
    },
    "2021-05": {
     "trades": 9,
     "sum_r_net": 5.345,
     "net_inr": 5312.91
    },
    "2021-06": {
     "trades": 2,
     "sum_r_net": 0.228,
     "net_inr": 218.91
    },
    "2021-07": {
     "trades": 8,
     "sum_r_net": -4.563,
     "net_inr": -4417.48
    },
    "2021-08": {
     "trades": 63,
     "sum_r_net": -6.843,
     "net_inr": -6753.4
    },
    "2021-09": {
     "trades": 20,
     "sum_r_net": 5.681,
     "net_inr": 5483.65
    },
    "2021-10": {
     "trades": 11,
     "sum_r_net": -6.683,
     "net_inr": -6565.8
    },
    "2021-11": {
     "trades": 40,
     "sum_r_net": -18.099,
     "net_inr": -18016.77
    },
    "2021-12": {
     "trades": 89,
     "sum_r_net": 13.017,
     "net_inr": 12634.83
    },
    "2022-01": {
     "trades": 10,
     "sum_r_net": -0.31,
     "net_inr": -281.96
    },
    "2022-02": {
     "trades": 82,
     "sum_r_net": -7.752,
     "net_inr": -8040.59
    },
    "2022-03": {
     "trades": 121,
     "sum_r_net": 12.461,
     "net_inr": 11904.83
    },
    "2022-04": {
     "trades": 11,
     "sum_r_net": -3.15,
     "net_inr": -2821.22
    },
    "2022-05": {
     "trades": 141,
     "sum_r_net": -8.489,
     "net_inr": -6972.38
    },
    "2022-06": {
     "trades": 125,
     "sum_r_net": 15.474,
     "net_inr": 15428.62
    },
    "2022-07": {
     "trades": 11,
     "sum_r_net": 1.28,
     "net_inr": 987.63
    },
    "2022-08": {
     "trades": 3,
     "sum_r_net": 2.161,
     "net_inr": 2119.5
    },
    "2022-09": {
     "trades": 8,
     "sum_r_net": -1.453,
     "net_inr": -1369.66
    },
    "2022-10": {
     "trades": 52,
     "sum_r_net": 13.664,
     "net_inr": 13734.29
    },
    "2022-11": {
     "trades": 34,
     "sum_r_net": 0.714,
     "net_inr": 719.04
    },
    "2022-12": {
     "trades": 27,
     "sum_r_net": 0.254,
     "net_inr": 69.58
    },
    "2023-01": {
     "trades": 81,
     "sum_r_net": -4.876,
     "net_inr": -4567.43
    },
    "2023-02": {
     "trades": 91,
     "sum_r_net": -18.549,
     "net_inr": -17622.59
    },
    "2023-03": {
     "trades": 93,
     "sum_r_net": 12.044,
     "net_inr": 11975.83
    },
    "2023-04": {
     "trades": 45,
     "sum_r_net": 40.12,
     "net_inr": 39483.09
    },
    "2023-05": {
     "trades": 13,
     "sum_r_net": 2.424,
     "net_inr": 2384.72
    },
    "2023-06": {
     "trades": 4,
     "sum_r_net": 1.382,
     "net_inr": 1362.89
    },
    "2023-07": {
     "trades": 11,
     "sum_r_net": -1.063,
     "net_inr": -1112.59
    },
    "2023-08": {
     "trades": 16,
     "sum_r_net": -1.416,
     "net_inr": -1355.27
    },
    "2023-09": {
     "trades": 2,
     "sum_r_net": -0.119,
     "net_inr": -118.49
    },
    "2023-10": {
     "trades": 16,
     "sum_r_net": -0.788,
     "net_inr": -672.62
    },
    "2023-11": {
     "trades": 54,
     "sum_r_net": 19.684,
     "net_inr": 19128.04
    },
    "2023-12": {
     "trades": 4,
     "sum_r_net": 0.092,
     "net_inr": 102.35
    },
    "2024-01": {
     "trades": 14,
     "sum_r_net": -4.713,
     "net_inr": -4399.48
    },
    "2024-02": {
     "trades": 33,
     "sum_r_net": -1.12,
     "net_inr": -604.46
    },
    "2024-03": {
     "trades": 36,
     "sum_r_net": 2.67,
     "net_inr": 2517.57
    },
    "2024-04": {
     "trades": 22,
     "sum_r_net": 5.25,
     "net_inr": 5261.3
    },
    "2024-05": {
     "trades": 24,
     "sum_r_net": 7.469,
     "net_inr": 6778.99
    },
    "2024-06": {
     "trades": 5,
     "sum_r_net": 6.196,
     "net_inr": 6126.36
    },
    "2024-07": {
     "trades": 6,
     "sum_r_net": -1.65,
     "net_inr": -1644.47
    },
    "2024-08": {
     "trades": 22,
     "sum_r_net": -1.594,
     "net_inr": -1628.75
    },
    "2024-09": {
     "trades": 24,
     "sum_r_net": -12.623,
     "net_inr": -12327.62
    },
    "2024-10": {
     "trades": 82,
     "sum_r_net": -19.687,
     "net_inr": -18641.12
    },
    "2024-11": {
     "trades": 141,
     "sum_r_net": 2.95,
     "net_inr": 3561.27
    },
    "2024-12": {
     "trades": 34,
     "sum_r_net": -8.362,
     "net_inr": -7978.22
    },
    "2025-01": {
     "trades": 148,
     "sum_r_net": -24.177,
     "net_inr": -22279.04
    },
    "2025-02": {
     "trades": 103,
     "sum_r_net": -10.894,
     "net_inr": -8987.88
    },
    "2025-03": {
     "trades": 103,
     "sum_r_net": 49.079,
     "net_inr": 47363.2
    },
    "2025-04": {
     "trades": 23,
     "sum_r_net": 14.728,
     "net_inr": 14036.72
    },
    "2025-05": {
     "trades": 4,
     "sum_r_net": 3.182,
     "net_inr": 3173.42
    },
    "2025-06": {
     "trades": 4,
     "sum_r_net": 1.499,
     "net_inr": 1096.6
    },
    "2025-07": {
     "trades": 17,
     "sum_r_net": -15.585,
     "net_inr": -14733.6
    },
    "2025-08": {
     "trades": 73,
     "sum_r_net": -5.915,
     "net_inr": -6067.59
    },
    "2025-09": {
     "trades": 30,
     "sum_r_net": 12.259,
     "net_inr": 12044.46
    },
    "2025-10": {
     "trades": 30,
     "sum_r_net": 15.2,
     "net_inr": 14350.41
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.0446,
  "lower": -0.0179,
  "upper": 0.1147,
  "p_le_0": 0.1194,
  "blocks": 64
 },
 "stress_costs": {
  "trades": 2419,
  "win_rate": 0.489,
  "avg_r": 0.1054,
  "avg_r_net": -0.0161,
  "sum_r_net": -38.93,
  "profit_factor": 0.955,
  "max_drawdown_r": 126.47,
  "net_inr": -31513.29,
  "costs_inr": 284733.5,
  "avg_hold_days": 5.2,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 88,
    "avg_r_net": 0.2448
   },
   "2021": {
    "trades": 302,
    "avg_r_net": -0.071
   },
   "2022": {
    "trades": 670,
    "avg_r_net": 0.0038
   },
   "2023": {
    "trades": 383,
    "avg_r_net": 0.0122
   },
   "2024": {
    "trades": 457,
    "avg_r_net": -0.1171
   },
   "2025": {
    "trades": 519,
    "avg_r_net": 0.014
   }
  }
 },
 "stress_slippage": {
  "trades": 2418,
  "win_rate": 0.5058,
  "avg_r": 0.0756,
  "avg_r_net": 0.0156,
  "sum_r_net": 37.84,
  "profit_factor": 1.047,
  "max_drawdown_r": 91.19,
  "net_inr": 43338.55,
  "costs_inr": 140621.77,
  "avg_hold_days": 5.2,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 88,
    "avg_r_net": 0.2708
   },
   "2021": {
    "trades": 302,
    "avg_r_net": -0.0384
   },
   "2022": {
    "trades": 670,
    "avg_r_net": 0.0328
   },
   "2023": {
    "trades": 382,
    "avg_r_net": 0.0469
   },
   "2024": {
    "trades": 457,
    "avg_r_net": -0.083
   },
   "2025": {
    "trades": 519,
    "avg_r_net": 0.0455
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 2418,
  "win_rate": 0.4847,
  "avg_r": 0.0347,
  "avg_r_net": -0.0243,
  "sum_r_net": -58.71,
  "profit_factor": 0.93,
  "max_drawdown_r": 139.57,
  "net_inr": -51648.82,
  "costs_inr": 138167.35,
  "avg_hold_days": 5.2,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 88,
    "avg_r_net": 0.23
   },
   "2021": {
    "trades": 302,
    "avg_r_net": -0.0797
   },
   "2022": {
    "trades": 670,
    "avg_r_net": -0.0016
   },
   "2023": {
    "trades": 382,
    "avg_r_net": -0.0008
   },
   "2024": {
    "trades": 457,
    "avg_r_net": -0.1224
   },
   "2025": {
    "trades": 519,
    "avg_r_net": 0.0047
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
   "trades": 2331,
   "win_rate": 0.5178,
   "avg_r": 0.0959,
   "avg_r_net": 0.035,
   "sum_r_net": 81.52,
   "profit_factor": 1.106,
   "max_drawdown_r": 76.73,
   "net_inr": 84908.52,
   "costs_inr": 137508.0,
   "avg_hold_days": 5.2,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 302,
     "avg_r_net": -0.0082
    },
    "2022": {
     "trades": 670,
     "avg_r_net": 0.0577
    },
    "2023": {
     "trades": 383,
     "avg_r_net": 0.0812
    },
    "2024": {
     "trades": 457,
     "avg_r_net": -0.0542
    },
    "2025": {
     "trades": 519,
     "avg_r_net": 0.0752
    }
   }
  },
  "base_by_year": {
   "2021": -0.0082,
   "2022": 0.0577,
   "2023": 0.0812,
   "2024": -0.0542,
   "2025": 0.0752
  },
  "eligible_training_trades": {
   "2021": {
    "base": 88
   },
   "2022": {
    "base": 386
   },
   "2023": {
    "base": 1011
   },
   "2024": {
    "base": 1441
   },
   "2025": {
    "base": 1884
   }
  }
 },
 "sensitivity": {
  "base": 0.0446
 },
 "pbo": {
  "pbo": null,
  "splits": 0,
  "median_logit": null
 },
 "halves": {
  "top100": 0.0153,
  "next100": 0.073
 },
 "top5_symbols": [
  "BSE",
  "PIDILITIND",
  "LICHSGFIN",
  "LT",
  "DIVISLAB"
 ],
 "suspect_windows": {
  "trades_dropped": 59,
  "their_avg_r_net": -0.0585,
  "avg_r_net_if_kept": 0.0422
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 1 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
