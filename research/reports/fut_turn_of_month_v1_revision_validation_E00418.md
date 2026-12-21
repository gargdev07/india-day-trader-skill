# fut_turn_of_month@1: revision_validation stage

Experiment E00418, 2026-12-12. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | -0.0142 | **no** |
| costs x2.0 | avg net R > 0 | 0.1449 | yes |
| slippage 5.0 bps | avg net R > 0 | 0.1254 | yes |
| walk-forward out of sample | avg net R > 0 | 0.1483 | yes |
| positive years (base rules) | >= 3 of 5 | 3 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.5595 | **no** |
| NIFTY and BANKNIFTY | avg net R > 0 | {'NIFTY': 0.1486, 'BANKNIFTY': 0.1645} | yes |
| without the 5 best trades | avg net R > 0 | 0.0682 | yes |

```json
{
 "base": {
  "trades": 114,
  "win_rate": 0.5526,
  "avg_r": 0.1681,
  "avg_r_net": 0.1565,
  "sum_r_net": 17.84,
  "profit_factor": 1.539,
  "max_drawdown_r": 8.46,
  "net_inr": 225752.16,
  "costs_inr": 23628.58,
  "avg_hold_days": 6.7,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 12,
    "avg_r_net": 0.3221
   },
   "2021": {
    "trades": 22,
    "avg_r_net": 0.1693
   },
   "2022": {
    "trades": 20,
    "avg_r_net": 0.4044
   },
   "2023": {
    "trades": 20,
    "avg_r_net": 0.3757
   },
   "2024": {
    "trades": 22,
    "avg_r_net": -0.0902
   },
   "2025": {
    "trades": 18,
    "avg_r_net": -0.1871
   }
  },
  "performance": {
   "trades": 114,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 0.648,
   "sortino": 1.089,
   "recovery_factor": 2.108,
   "worst_trade_r": -1.267,
   "tail_loss_5pct_r": -1.0835,
   "worst_month_r": -3.055,
   "round_trips_per_year": 21.4,
   "turnover_inr_per_year": 31388136.0,
   "cost_to_gross_profit": 0.0284,
   "cost_to_total_gross": 0.0947,
   "exposure": 0.2335,
   "avg_open_positions": 0.453,
   "max_consecutive_losses": 6,
   "positive_months": 0.4688,
   "monthly": {
    "2020-07": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2020-08": {
     "trades": 2,
     "sum_r_net": -1.406,
     "net_inr": -28496.16
    },
    "2020-09": {
     "trades": 2,
     "sum_r_net": -0.184,
     "net_inr": -2153.58
    },
    "2020-10": {
     "trades": 3,
     "sum_r_net": 2.022,
     "net_inr": 52800.28
    },
    "2020-11": {
     "trades": 1,
     "sum_r_net": 0.822,
     "net_inr": 22853.92
    },
    "2020-12": {
     "trades": 2,
     "sum_r_net": 1.547,
     "net_inr": 27759.73
    },
    "2021-01": {
     "trades": 2,
     "sum_r_net": 1.065,
     "net_inr": 17014.83
    },
    "2021-02": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2021-03": {
     "trades": 2,
     "sum_r_net": 2.057,
     "net_inr": 36806.82
    },
    "2021-04": {
     "trades": 2,
     "sum_r_net": -0.483,
     "net_inr": -13903.19
    },
    "2021-05": {
     "trades": 2,
     "sum_r_net": -0.079,
     "net_inr": -1591.21
    },
    "2021-06": {
     "trades": 2,
     "sum_r_net": 2.032,
     "net_inr": 31307.43
    },
    "2021-07": {
     "trades": 3,
     "sum_r_net": -1.59,
     "net_inr": -17780.2
    },
    "2021-08": {
     "trades": 1,
     "sum_r_net": 1.108,
     "net_inr": 17332.25
    },
    "2021-09": {
     "trades": 3,
     "sum_r_net": 2.604,
     "net_inr": 27482.95
    },
    "2021-10": {
     "trades": 3,
     "sum_r_net": -3.055,
     "net_inr": -45276.2
    },
    "2021-11": {
     "trades": 2,
     "sum_r_net": -2.032,
     "net_inr": -33374.29
    },
    "2021-12": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2022-01": {
     "trades": 2,
     "sum_r_net": 3.163,
     "net_inr": 56503.82
    },
    "2022-02": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2022-03": {
     "trades": 2,
     "sum_r_net": -1.768,
     "net_inr": -40434.49
    },
    "2022-04": {
     "trades": 2,
     "sum_r_net": 2.099,
     "net_inr": 45683.62
    },
    "2022-05": {
     "trades": 2,
     "sum_r_net": -1.463,
     "net_inr": -25726.1
    },
    "2022-06": {
     "trades": 2,
     "sum_r_net": 0.425,
     "net_inr": 8210.85
    },
    "2022-07": {
     "trades": 2,
     "sum_r_net": 0.032,
     "net_inr": 831.38
    },
    "2022-08": {
     "trades": 2,
     "sum_r_net": 3.815,
     "net_inr": 48440.42
    },
    "2022-09": {
     "trades": 2,
     "sum_r_net": 2.289,
     "net_inr": 31555.38
    },
    "2022-10": {
     "trades": 2,
     "sum_r_net": 1.458,
     "net_inr": 25839.76
    },
    "2022-11": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2022-12": {
     "trades": 2,
     "sum_r_net": 1.296,
     "net_inr": 11382.27
    },
    "2023-01": {
     "trades": 2,
     "sum_r_net": -0.095,
     "net_inr": -919.93
    },
    "2023-02": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2023-03": {
     "trades": 2,
     "sum_r_net": 1.003,
     "net_inr": 12780.19
    },
    "2023-04": {
     "trades": 2,
     "sum_r_net": 2.102,
     "net_inr": 30304.23
    },
    "2023-05": {
     "trades": 2,
     "sum_r_net": 2.812,
     "net_inr": 23183.12
    },
    "2023-06": {
     "trades": 2,
     "sum_r_net": -0.021,
     "net_inr": -68.85
    },
    "2023-07": {
     "trades": 3,
     "sum_r_net": 2.406,
     "net_inr": 16661.53
    },
    "2023-08": {
     "trades": 1,
     "sum_r_net": -1.035,
     "net_inr": -7854.79
    },
    "2023-09": {
     "trades": 2,
     "sum_r_net": 0.626,
     "net_inr": 4317.58
    },
    "2023-10": {
     "trades": 2,
     "sum_r_net": -1.47,
     "net_inr": -13074.93
    },
    "2023-11": {
     "trades": 2,
     "sum_r_net": 1.619,
     "net_inr": 16476.34
    },
    "2023-12": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2024-01": {
     "trades": 2,
     "sum_r_net": -0.529,
     "net_inr": -6058.25
    },
    "2024-02": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2024-03": {
     "trades": 2,
     "sum_r_net": 1.236,
     "net_inr": 17439.1
    },
    "2024-04": {
     "trades": 2,
     "sum_r_net": 1.562,
     "net_inr": 18823.46
    },
    "2024-05": {
     "trades": 2,
     "sum_r_net": -0.043,
     "net_inr": 398.92
    },
    "2024-06": {
     "trades": 2,
     "sum_r_net": -2.048,
     "net_inr": -22667.61
    },
    "2024-07": {
     "trades": 2,
     "sum_r_net": 1.12,
     "net_inr": 13728.29
    },
    "2024-08": {
     "trades": 2,
     "sum_r_net": -2.044,
     "net_inr": -31143.53
    },
    "2024-09": {
     "trades": 2,
     "sum_r_net": 0.321,
     "net_inr": 3713.76
    },
    "2024-10": {
     "trades": 2,
     "sum_r_net": -2.298,
     "net_inr": -32926.16
    },
    "2024-11": {
     "trades": 2,
     "sum_r_net": -0.575,
     "net_inr": -3996.61
    },
    "2024-12": {
     "trades": 2,
     "sum_r_net": 0.815,
     "net_inr": 17452.64
    },
    "2025-01": {
     "trades": 2,
     "sum_r_net": -0.029,
     "net_inr": -2361.0
    },
    "2025-02": {
     "trades": 2,
     "sum_r_net": 1.789,
     "net_inr": 74395.74
    },
    "2025-03": {
     "trades": 2,
     "sum_r_net": -1.223,
     "net_inr": -44286.09
    },
    "2025-04": {
     "trades": 2,
     "sum_r_net": -0.971,
     "net_inr": -35500.9
    },
    "2025-05": {
     "trades": 2,
     "sum_r_net": 0.054,
     "net_inr": 3737.49
    },
    "2025-06": {
     "trades": 2,
     "sum_r_net": -0.129,
     "net_inr": -8851.5
    },
    "2025-07": {
     "trades": 2,
     "sum_r_net": 0.53,
     "net_inr": 20775.08
    },
    "2025-08": {
     "trades": 2,
     "sum_r_net": -0.981,
     "net_inr": -31075.08
    },
    "2025-09": {
     "trades": 4,
     "sum_r_net": -2.436,
     "net_inr": -60720.37
    },
    "2025-10": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.1565,
  "lower": -0.0142,
  "upper": 0.3331,
  "p_le_0": 0.067,
  "blocks": 55
 },
 "stress_costs": {
  "trades": 114,
  "win_rate": 0.5526,
  "avg_r": 0.1681,
  "avg_r_net": 0.1449,
  "sum_r_net": 16.51,
  "profit_factor": 1.49,
  "max_drawdown_r": 8.95,
  "net_inr": 202123.46,
  "costs_inr": 47257.16,
  "avg_hold_days": 6.7,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 12,
    "avg_r_net": 0.3146
   },
   "2021": {
    "trades": 22,
    "avg_r_net": 0.1601
   },
   "2022": {
    "trades": 20,
    "avg_r_net": 0.3956
   },
   "2023": {
    "trades": 20,
    "avg_r_net": 0.3602
   },
   "2024": {
    "trades": 22,
    "avg_r_net": -0.1034
   },
   "2025": {
    "trades": 18,
    "avg_r_net": -0.2015
   }
  }
 },
 "stress_slippage": {
  "trades": 114,
  "win_rate": 0.5439,
  "avg_r": 0.1368,
  "avg_r_net": 0.1254,
  "sum_r_net": 14.29,
  "profit_factor": 1.419,
  "max_drawdown_r": 9.32,
  "net_inr": 167876.78,
  "costs_inr": 23624.96,
  "avg_hold_days": 6.7,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 12,
    "avg_r_net": 0.2941
   },
   "2021": {
    "trades": 22,
    "avg_r_net": 0.1399
   },
   "2022": {
    "trades": 20,
    "avg_r_net": 0.3734
   },
   "2023": {
    "trades": 20,
    "avg_r_net": 0.3304
   },
   "2024": {
    "trades": 22,
    "avg_r_net": -0.1165
   },
   "2025": {
    "trades": 18,
    "avg_r_net": -0.2127
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 114,
  "win_rate": 0.5175,
  "avg_r": 0.0868,
  "avg_r_net": 0.0756,
  "sum_r_net": 8.62,
  "profit_factor": 1.241,
  "max_drawdown_r": 10.75,
  "net_inr": 71418.1,
  "costs_inr": 23618.9,
  "avg_hold_days": 6.7,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 12,
    "avg_r_net": 0.2491
   },
   "2021": {
    "trades": 22,
    "avg_r_net": 0.0927
   },
   "2022": {
    "trades": 20,
    "avg_r_net": 0.3238
   },
   "2023": {
    "trades": 20,
    "avg_r_net": 0.2588
   },
   "2024": {
    "trades": 22,
    "avg_r_net": -0.1586
   },
   "2025": {
    "trades": 18,
    "avg_r_net": -0.2538
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "base",
   "2022": "days_after=4,days_before=2",
   "2023": "days_before=2",
   "2024": "days_before=2",
   "2025": "days_before=2"
  },
  "oos": {
   "trades": 108,
   "win_rate": 0.5556,
   "avg_r": 0.1602,
   "avg_r_net": 0.1483,
   "sum_r_net": 16.01,
   "profit_factor": 1.486,
   "max_drawdown_r": 9.49,
   "net_inr": 109640.77,
   "costs_inr": 21353.6,
   "avg_hold_days": 6.1,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 22,
     "avg_r_net": 0.1693
    },
    "2022": {
     "trades": 24,
     "avg_r_net": 0.1881
    },
    "2023": {
     "trades": 24,
     "avg_r_net": 0.5137
    },
    "2024": {
     "trades": 24,
     "avg_r_net": -0.1684
    },
    "2025": {
     "trades": 14,
     "avg_r_net": -0.0367
    }
   }
  },
  "base_by_year": {
   "2021": 0.1693,
   "2022": 0.4044,
   "2023": 0.3757,
   "2024": -0.0902,
   "2025": -0.1871
  },
  "eligible_training_trades": {
   "2021": {
    "base": 10,
    "days_after=2,days_before=2": 10,
    "days_after=2": 10,
    "days_after=2,days_before=4": 10,
    "days_before=2": 10,
    "days_before=4": 10,
    "days_after=4,days_before=2": 10,
    "days_after=4": 10,
    "days_after=4,days_before=4": 10
   },
   "2022": {
    "base": 32,
    "days_after=2,days_before=2": 32,
    "days_after=2": 32,
    "days_after=2,days_before=4": 32,
    "days_before=2": 32,
    "days_before=4": 32,
    "days_after=4,days_before=2": 32,
    "days_after=4": 32,
    "days_after=4,days_before=4": 32
   },
   "2023": {
    "base": 52,
    "days_after=2,days_before=2": 56,
    "days_after=2": 52,
    "days_after=2,days_before=4": 56,
    "days_before=2": 56,
    "days_before=4": 56,
    "days_after=4,days_before=2": 56,
    "days_after=4": 52,
    "days_after=4,days_before=4": 56
   },
   "2024": {
    "base": 72,
    "days_after=2,days_before=2": 80,
    "days_after=2": 72,
    "days_after=2,days_before=4": 80,
    "days_before=2": 80,
    "days_before=4": 80,
    "days_after=4,days_before=2": 80,
    "days_after=4": 72,
    "days_after=4,days_before=4": 80
   },
   "2025": {
    "base": 94,
    "days_after=2,days_before=2": 104,
    "days_after=2": 94,
    "days_after=2,days_before=4": 100,
    "days_before=2": 104,
    "days_before=4": 100,
    "days_after=4,days_before=2": 104,
    "days_after=4": 94,
    "days_after=4,days_before=4": 100
   }
  }
 },
 "sensitivity": {
  "base": 0.1565,
  "days_after=2,days_before=2": 0.1708,
  "days_after=2": 0.093,
  "days_after=2,days_before=4": 0.1187,
  "days_before=2": 0.2456,
  "days_before=4": 0.1895,
  "days_after=4,days_before=2": 0.2108,
  "days_after=4": 0.1003,
  "days_after=4,days_before=4": 0.1435
 },
 "pbo": {
  "pbo": 0.5595,
  "splits": 252,
  "median_logit": 0.0
 },
 "halves": {
  "NIFTY": 0.1486,
  "BANKNIFTY": 0.1645
 },
 "top5_symbols": [
  "NIFTY 2021-08-26",
  "NIFTY 2022-07-26",
  "NIFTY 2023-06-27",
  "BANKNIFTY 2021-12-28",
  "NIFTY 2023-04-25"
 ],
 "suspect_windows": {
  "trades_dropped": 0,
  "their_avg_r_net": null,
  "avg_r_net_if_kept": 0.1565
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
