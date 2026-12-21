# fut_basis_reversion@1: revision_validation stage

Experiment E00413, 2026-12-12. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | -0.0092 | **no** |
| costs x2.0 | avg net R > 0 | 0.067 | yes |
| slippage 5.0 bps | avg net R > 0 | 0.0473 | yes |
| walk-forward out of sample | avg net R > 0 | 0.0618 | yes |
| positive years (base rules) | >= 3 of 5 | 4 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.7262 | **no** |
| NIFTY and BANKNIFTY | avg net R > 0 | {'NIFTY': 0.0291, 'BANKNIFTY': 0.1368} | yes |
| without the 5 best trades | avg net R > 0 | 0.0429 | yes |

```json
{
 "base": {
  "trades": 177,
  "win_rate": 0.5763,
  "avg_r": 0.0947,
  "avg_r_net": 0.0808,
  "sum_r_net": 14.31,
  "profit_factor": 1.363,
  "max_drawdown_r": 6.57,
  "net_inr": 674483.89,
  "costs_inr": 52711.79,
  "avg_hold_days": 7.1,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 16,
    "avg_r_net": -0.1333
   },
   "2021": {
    "trades": 37,
    "avg_r_net": 0.0979
   },
   "2022": {
    "trades": 29,
    "avg_r_net": 0.0561
   },
   "2023": {
    "trades": 35,
    "avg_r_net": -0.1242
   },
   "2024": {
    "trades": 34,
    "avg_r_net": 0.182
   },
   "2025": {
    "trades": 26,
    "avg_r_net": 0.3597
   }
  },
  "performance": {
   "trades": 177,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 0.63,
   "sortino": 1.055,
   "recovery_factor": 2.179,
   "worst_trade_r": -1.2006,
   "tail_loss_5pct_r": -1.0694,
   "worst_month_r": -2.742,
   "round_trips_per_year": 33.2,
   "turnover_inr_per_year": 70062716.0,
   "cost_to_gross_profit": 0.0353,
   "cost_to_total_gross": 0.0725,
   "exposure": 0.5038,
   "avg_open_positions": 0.739,
   "max_consecutive_losses": 5,
   "positive_months": 0.5312,
   "monthly": {
    "2020-07": {
     "trades": 4,
     "sum_r_net": -0.346,
     "net_inr": -11297.81
    },
    "2020-08": {
     "trades": 2,
     "sum_r_net": -0.419,
     "net_inr": -13335.7
    },
    "2020-09": {
     "trades": 3,
     "sum_r_net": 1.505,
     "net_inr": 57668.66
    },
    "2020-10": {
     "trades": 2,
     "sum_r_net": -0.334,
     "net_inr": -6854.14
    },
    "2020-11": {
     "trades": 2,
     "sum_r_net": -0.56,
     "net_inr": -10354.78
    },
    "2020-12": {
     "trades": 3,
     "sum_r_net": -1.978,
     "net_inr": -31121.98
    },
    "2021-01": {
     "trades": 5,
     "sum_r_net": 1.127,
     "net_inr": 22538.29
    },
    "2021-02": {
     "trades": 6,
     "sum_r_net": -2.113,
     "net_inr": -46135.51
    },
    "2021-03": {
     "trades": 2,
     "sum_r_net": 1.218,
     "net_inr": 41151.01
    },
    "2021-04": {
     "trades": 1,
     "sum_r_net": 1.283,
     "net_inr": 46346.41
    },
    "2021-05": {
     "trades": 4,
     "sum_r_net": -0.202,
     "net_inr": 824.12
    },
    "2021-06": {
     "trades": 1,
     "sum_r_net": 0.484,
     "net_inr": 6856.42
    },
    "2021-07": {
     "trades": 2,
     "sum_r_net": -1.41,
     "net_inr": -19589.51
    },
    "2021-08": {
     "trades": 2,
     "sum_r_net": 0.623,
     "net_inr": 11847.78
    },
    "2021-09": {
     "trades": 4,
     "sum_r_net": -1.066,
     "net_inr": -15162.74
    },
    "2021-10": {
     "trades": 1,
     "sum_r_net": -1.036,
     "net_inr": -17828.93
    },
    "2021-11": {
     "trades": 7,
     "sum_r_net": 3.63,
     "net_inr": 69955.03
    },
    "2021-12": {
     "trades": 2,
     "sum_r_net": 1.085,
     "net_inr": 28138.71
    },
    "2022-01": {
     "trades": 3,
     "sum_r_net": 0.279,
     "net_inr": 6572.33
    },
    "2022-02": {
     "trades": 3,
     "sum_r_net": -2.185,
     "net_inr": -59470.32
    },
    "2022-03": {
     "trades": 2,
     "sum_r_net": -0.869,
     "net_inr": -30650.53
    },
    "2022-04": {
     "trades": 3,
     "sum_r_net": 0.416,
     "net_inr": -2075.47
    },
    "2022-05": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2022-06": {
     "trades": 2,
     "sum_r_net": 1.563,
     "net_inr": 45174.11
    },
    "2022-07": {
     "trades": 1,
     "sum_r_net": -0.639,
     "net_inr": -10453.69
    },
    "2022-08": {
     "trades": 3,
     "sum_r_net": 1.464,
     "net_inr": 25157.56
    },
    "2022-09": {
     "trades": 2,
     "sum_r_net": -0.324,
     "net_inr": -6489.24
    },
    "2022-10": {
     "trades": 4,
     "sum_r_net": 1.282,
     "net_inr": 24278.02
    },
    "2022-11": {
     "trades": 2,
     "sum_r_net": 0.02,
     "net_inr": -135.5
    },
    "2022-12": {
     "trades": 3,
     "sum_r_net": 0.083,
     "net_inr": 1665.11
    },
    "2023-01": {
     "trades": 4,
     "sum_r_net": -1.605,
     "net_inr": -26749.93
    },
    "2023-02": {
     "trades": 3,
     "sum_r_net": -0.679,
     "net_inr": -10921.3
    },
    "2023-03": {
     "trades": 2,
     "sum_r_net": 0.28,
     "net_inr": 5837.62
    },
    "2023-04": {
     "trades": 2,
     "sum_r_net": 0.111,
     "net_inr": 1849.02
    },
    "2023-05": {
     "trades": 5,
     "sum_r_net": 0.643,
     "net_inr": 7775.19
    },
    "2023-06": {
     "trades": 2,
     "sum_r_net": -0.466,
     "net_inr": -5490.9
    },
    "2023-07": {
     "trades": 3,
     "sum_r_net": -0.97,
     "net_inr": -12076.75
    },
    "2023-08": {
     "trades": 3,
     "sum_r_net": -0.102,
     "net_inr": -674.4
    },
    "2023-09": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2023-10": {
     "trades": 4,
     "sum_r_net": 0.796,
     "net_inr": 10920.21
    },
    "2023-11": {
     "trades": 1,
     "sum_r_net": -0.146,
     "net_inr": -1718.73
    },
    "2023-12": {
     "trades": 6,
     "sum_r_net": -1.66,
     "net_inr": -13728.09
    },
    "2024-01": {
     "trades": 4,
     "sum_r_net": 1.214,
     "net_inr": 21960.82
    },
    "2024-02": {
     "trades": 2,
     "sum_r_net": -0.091,
     "net_inr": -3039.17
    },
    "2024-03": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2024-04": {
     "trades": 4,
     "sum_r_net": -2.742,
     "net_inr": -37698.27
    },
    "2024-05": {
     "trades": 4,
     "sum_r_net": -0.581,
     "net_inr": -11059.64
    },
    "2024-06": {
     "trades": 2,
     "sum_r_net": 2.484,
     "net_inr": 68241.11
    },
    "2024-07": {
     "trades": 1,
     "sum_r_net": 0.367,
     "net_inr": 9695.7
    },
    "2024-08": {
     "trades": 2,
     "sum_r_net": -0.342,
     "net_inr": -12422.74
    },
    "2024-09": {
     "trades": 6,
     "sum_r_net": -0.38,
     "net_inr": -6174.24
    },
    "2024-10": {
     "trades": 5,
     "sum_r_net": 2.225,
     "net_inr": 28342.85
    },
    "2024-11": {
     "trades": 3,
     "sum_r_net": 2.104,
     "net_inr": 47856.08
    },
    "2024-12": {
     "trades": 2,
     "sum_r_net": 1.915,
     "net_inr": 40356.67
    },
    "2025-01": {
     "trades": 3,
     "sum_r_net": 1.014,
     "net_inr": 45414.46
    },
    "2025-02": {
     "trades": 2,
     "sum_r_net": 0.347,
     "net_inr": 16863.51
    },
    "2025-03": {
     "trades": 3,
     "sum_r_net": 0.364,
     "net_inr": 14538.61
    },
    "2025-04": {
     "trades": 3,
     "sum_r_net": 2.49,
     "net_inr": 162870.3
    },
    "2025-05": {
     "trades": 5,
     "sum_r_net": 1.413,
     "net_inr": 76494.73
    },
    "2025-06": {
     "trades": 1,
     "sum_r_net": 0.373,
     "net_inr": 16737.17
    },
    "2025-07": {
     "trades": 1,
     "sum_r_net": 0.661,
     "net_inr": 30170.96
    },
    "2025-08": {
     "trades": 3,
     "sum_r_net": 1.646,
     "net_inr": 71249.03
    },
    "2025-09": {
     "trades": 1,
     "sum_r_net": 1.072,
     "net_inr": 34397.32
    },
    "2025-10": {
     "trades": 4,
     "sum_r_net": -0.029,
     "net_inr": -2551.02
    }
   }
  }
 },
 "bootstrap": {
  "mean": 0.0808,
  "lower": -0.0092,
  "upper": 0.1751,
  "p_le_0": 0.0708,
  "blocks": 61
 },
 "stress_costs": {
  "trades": 177,
  "win_rate": 0.5706,
  "avg_r": 0.0947,
  "avg_r_net": 0.067,
  "sum_r_net": 11.86,
  "profit_factor": 1.293,
  "max_drawdown_r": 7.42,
  "net_inr": 621772.12,
  "costs_inr": 105423.58,
  "avg_hold_days": 7.1,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 16,
    "avg_r_net": -0.1409
   },
   "2021": {
    "trades": 37,
    "avg_r_net": 0.0876
   },
   "2022": {
    "trades": 29,
    "avg_r_net": 0.0446
   },
   "2023": {
    "trades": 35,
    "avg_r_net": -0.1431
   },
   "2024": {
    "trades": 34,
    "avg_r_net": 0.1668
   },
   "2025": {
    "trades": 26,
    "avg_r_net": 0.343
   }
  }
 },
 "stress_slippage": {
  "trades": 177,
  "win_rate": 0.565,
  "avg_r": 0.061,
  "avg_r_net": 0.0473,
  "sum_r_net": 8.38,
  "profit_factor": 1.202,
  "max_drawdown_r": 8.91,
  "net_inr": 550444.27,
  "costs_inr": 52706.51,
  "avg_hold_days": 7.1,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 16,
    "avg_r_net": -0.1544
   },
   "2021": {
    "trades": 37,
    "avg_r_net": 0.069
   },
   "2022": {
    "trades": 29,
    "avg_r_net": 0.0249
   },
   "2023": {
    "trades": 35,
    "avg_r_net": -0.1664
   },
   "2024": {
    "trades": 34,
    "avg_r_net": 0.148
   },
   "2025": {
    "trades": 26,
    "avg_r_net": 0.3218
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 177,
  "win_rate": 0.5085,
  "avg_r": 0.0067,
  "avg_r_net": -0.0067,
  "sum_r_net": -1.18,
  "profit_factor": 0.974,
  "max_drawdown_r": 14.72,
  "net_inr": 343711.6,
  "costs_inr": 52697.68,
  "avg_hold_days": 7.1,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 16,
    "avg_r_net": -0.1887
   },
   "2021": {
    "trades": 37,
    "avg_r_net": 0.0223
   },
   "2022": {
    "trades": 29,
    "avg_r_net": -0.0256
   },
   "2023": {
    "trades": 35,
    "avg_r_net": -0.2338
   },
   "2024": {
    "trades": 34,
    "avg_r_net": 0.093
   },
   "2025": {
    "trades": 26,
    "avg_r_net": 0.2605
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "lookback=42,z_entry=1.0",
   "2022": "lookback=42",
   "2023": "lookback=42",
   "2024": "lookback=42",
   "2025": "lookback=42"
  },
  "oos": {
   "trades": 198,
   "win_rate": 0.5657,
   "avg_r": 0.0752,
   "avg_r_net": 0.0618,
   "sum_r_net": 12.23,
   "profit_factor": 1.27,
   "max_drawdown_r": 9.05,
   "net_inr": 648182.51,
   "costs_inr": 57386.45,
   "avg_hold_days": 6.6,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 64,
     "avg_r_net": 0.0782
    },
    "2022": {
     "trades": 34,
     "avg_r_net": -0.0526
    },
    "2023": {
     "trades": 35,
     "avg_r_net": -0.0948
    },
    "2024": {
     "trades": 37,
     "avg_r_net": 0.0996
    },
    "2025": {
     "trades": 28,
     "avg_r_net": 0.3088
    }
   }
  },
  "base_by_year": {
   "2021": 0.0979,
   "2022": 0.0561,
   "2023": -0.1242,
   "2024": 0.182,
   "2025": 0.3597
  },
  "eligible_training_trades": {
   "2021": {
    "base": 16,
    "lookback=42,z_entry=1.0": 32,
    "lookback=42": 20,
    "lookback=42,z_entry=2.0": 9,
    "z_entry=1.0": 30,
    "z_entry=2.0": 7,
    "lookback=126,z_entry=1.0": 18,
    "lookback=126": 5,
    "lookback=126,z_entry=2.0": 3
   },
   "2022": {
    "base": 53,
    "lookback=42,z_entry=1.0": 97,
    "lookback=42": 53,
    "lookback=42,z_entry=2.0": 28,
    "z_entry=1.0": 86,
    "z_entry=2.0": 25,
    "lookback=126,z_entry=1.0": 65,
    "lookback=126": 34,
    "lookback=126,z_entry=2.0": 18
   },
   "2023": {
    "base": 81,
    "lookback=42,z_entry=1.0": 151,
    "lookback=42": 87,
    "lookback=42,z_entry=2.0": 52,
    "z_entry=1.0": 136,
    "z_entry=2.0": 46,
    "lookback=126,z_entry=1.0": 109,
    "lookback=126": 58,
    "lookback=126,z_entry=2.0": 36
   },
   "2024": {
    "base": 116,
    "lookback=42,z_entry=1.0": 203,
    "lookback=42": 122,
    "lookback=42,z_entry=2.0": 75,
    "z_entry=1.0": 189,
    "z_entry=2.0": 69,
    "lookback=126,z_entry=1.0": 150,
    "lookback=126": 84,
    "lookback=126,z_entry=2.0": 55
   },
   "2025": {
    "base": 151,
    "lookback=42,z_entry=1.0": 272,
    "lookback=42": 160,
    "lookback=42,z_entry=2.0": 100,
    "z_entry=1.0": 252,
    "z_entry=2.0": 90,
    "lookback=126,z_entry=1.0": 210,
    "lookback=126": 122,
    "lookback=126,z_entry=2.0": 74
   }
  }
 },
 "sensitivity": {
  "base": 0.0808,
  "lookback=42,z_entry=1.0": 0.0462,
  "lookback=42": 0.0931,
  "lookback=42,z_entry=2.0": 0.075,
  "z_entry=1.0": 0.0451,
  "z_entry=2.0": 0.1114,
  "lookback=126,z_entry=1.0": 0.0582,
  "lookback=126": 0.0889,
  "lookback=126,z_entry=2.0": 0.109
 },
 "pbo": {
  "pbo": 0.7262,
  "splits": 252,
  "median_logit": -0.4055
 },
 "halves": {
  "NIFTY": 0.0291,
  "BANKNIFTY": 0.1368
 },
 "top5_symbols": [
  "NIFTY 2024-06-04",
  "NIFTY 2024-09-30",
  "BANKNIFTY 2021-04-01",
  "BANKNIFTY 2025-08-13",
  "NIFTY 2025-05-08"
 ],
 "suspect_windows": {
  "trades_dropped": 0,
  "their_avg_r_net": null,
  "avg_r_net_if_kept": 0.0808
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
- Data revision: the same rules on corrected data. Its status does not change.
