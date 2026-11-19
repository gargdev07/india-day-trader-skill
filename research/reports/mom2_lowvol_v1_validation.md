# mom2_lowvol@1: validation stage

Experiment E00344, 2026-11-19. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.6125 | yes |
| costs x2.0 | avg net R > 0 | 0.9616 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.9859 | yes |
| walk-forward out of sample | avg net R > 0 | 0.6758 | yes |
| positive years (base rules) | >= 3 of 5 | 5 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | reported only (protocol v22) | 0.754 | yes |
| both universe halves | avg net R > 0 | {'top100': 0.7014, 'next100': 1.2126} | yes |
| without the 5 best stocks | avg net R > 0 | 0.6962 | yes |

```json
{
 "base": {
  "trades": 346,
  "win_rate": 0.5636,
  "avg_r": 1.041,
  "avg_r_net": 1.0013,
  "sum_r_net": 346.46,
  "profit_factor": 3.162,
  "max_drawdown_r": 38.31,
  "net_inr": 332830.66,
  "costs_inr": 12978.7,
  "avg_hold_days": 78.9,
  "data_ended": 14,
  "by_year": {
   "2020": {
    "trades": 36,
    "avg_r_net": 3.4542
   },
   "2021": {
    "trades": 53,
    "avg_r_net": 1.8093
   },
   "2022": {
    "trades": 64,
    "avg_r_net": 0.6746
   },
   "2023": {
    "trades": 69,
    "avg_r_net": 0.9012
   },
   "2024": {
    "trades": 61,
    "avg_r_net": 0.17
   },
   "2025": {
    "trades": 63,
    "avg_r_net": 0.1664
   }
  },
  "performance": {
   "trades": 346,
   "period": [
    "2020-07-01",
    "2025-10-31"
   ],
   "sharpe": 1.77,
   "sortino": 5.765,
   "recovery_factor": 9.043,
   "worst_trade_r": -6.9907,
   "tail_loss_5pct_r": -3.2928,
   "worst_month_r": -21.073,
   "round_trips_per_year": 64.8,
   "turnover_inr_per_year": 1293086.0,
   "cost_to_gross_profit": 0.0263,
   "cost_to_total_gross": 0.0375,
   "exposure": 0.9995,
   "avg_open_positions": 14.18,
   "max_consecutive_losses": 9,
   "positive_months": 0.7656,
   "monthly": {
    "2020-07": {
     "trades": 0,
     "sum_r_net": 0.0,
     "net_inr": 0.0
    },
    "2020-08": {
     "trades": 6,
     "sum_r_net": 2.868,
     "net_inr": 2473.94
    },
    "2020-09": {
     "trades": 4,
     "sum_r_net": 2.279,
     "net_inr": 2057.58
    },
    "2020-10": {
     "trades": 3,
     "sum_r_net": 4.823,
     "net_inr": 4704.03
    },
    "2020-11": {
     "trades": 3,
     "sum_r_net": -0.788,
     "net_inr": -748.81
    },
    "2020-12": {
     "trades": 5,
     "sum_r_net": 5.554,
     "net_inr": 5531.97
    },
    "2021-01": {
     "trades": 3,
     "sum_r_net": 1.961,
     "net_inr": 1984.71
    },
    "2021-02": {
     "trades": 4,
     "sum_r_net": 0.802,
     "net_inr": 833.55
    },
    "2021-03": {
     "trades": 6,
     "sum_r_net": 40.779,
     "net_inr": 39938.45
    },
    "2021-04": {
     "trades": 5,
     "sum_r_net": 4.075,
     "net_inr": 3606.08
    },
    "2021-05": {
     "trades": 5,
     "sum_r_net": 17.919,
     "net_inr": 17383.61
    },
    "2021-06": {
     "trades": 3,
     "sum_r_net": 1.832,
     "net_inr": 1728.82
    },
    "2021-07": {
     "trades": 5,
     "sum_r_net": 46.224,
     "net_inr": 45443.72
    },
    "2021-08": {
     "trades": 4,
     "sum_r_net": 5.322,
     "net_inr": 5233.64
    },
    "2021-09": {
     "trades": 3,
     "sum_r_net": 23.829,
     "net_inr": 22872.78
    },
    "2021-10": {
     "trades": 8,
     "sum_r_net": 6.725,
     "net_inr": 6676.94
    },
    "2021-11": {
     "trades": 2,
     "sum_r_net": 5.844,
     "net_inr": 5726.86
    },
    "2021-12": {
     "trades": 5,
     "sum_r_net": -4.374,
     "net_inr": -4171.13
    },
    "2022-01": {
     "trades": 5,
     "sum_r_net": 1.651,
     "net_inr": 1332.22
    },
    "2022-02": {
     "trades": 4,
     "sum_r_net": 21.225,
     "net_inr": 17250.38
    },
    "2022-03": {
     "trades": 7,
     "sum_r_net": -2.009,
     "net_inr": -2251.69
    },
    "2022-04": {
     "trades": 4,
     "sum_r_net": 3.803,
     "net_inr": 2965.9
    },
    "2022-05": {
     "trades": 4,
     "sum_r_net": 1.865,
     "net_inr": 1716.2
    },
    "2022-06": {
     "trades": 5,
     "sum_r_net": 5.158,
     "net_inr": 5129.86
    },
    "2022-07": {
     "trades": 4,
     "sum_r_net": -3.586,
     "net_inr": -3579.48
    },
    "2022-08": {
     "trades": 8,
     "sum_r_net": -2.156,
     "net_inr": -2170.62
    },
    "2022-09": {
     "trades": 7,
     "sum_r_net": 29.123,
     "net_inr": 27945.33
    },
    "2022-10": {
     "trades": 7,
     "sum_r_net": 1.293,
     "net_inr": 1370.91
    },
    "2022-11": {
     "trades": 5,
     "sum_r_net": 1.091,
     "net_inr": 1065.96
    },
    "2022-12": {
     "trades": 5,
     "sum_r_net": -1.343,
     "net_inr": -1288.5
    },
    "2023-01": {
     "trades": 5,
     "sum_r_net": 5.293,
     "net_inr": 4998.55
    },
    "2023-02": {
     "trades": 6,
     "sum_r_net": 13.6,
     "net_inr": 13495.24
    },
    "2023-03": {
     "trades": 6,
     "sum_r_net": -10.082,
     "net_inr": -10058.26
    },
    "2023-04": {
     "trades": 5,
     "sum_r_net": -1.446,
     "net_inr": -1387.8
    },
    "2023-05": {
     "trades": 4,
     "sum_r_net": 1.244,
     "net_inr": 1229.24
    },
    "2023-06": {
     "trades": 6,
     "sum_r_net": 11.233,
     "net_inr": 9999.96
    },
    "2023-07": {
     "trades": 6,
     "sum_r_net": 2.635,
     "net_inr": 2662.4
    },
    "2023-08": {
     "trades": 5,
     "sum_r_net": 13.765,
     "net_inr": 13580.54
    },
    "2023-09": {
     "trades": 8,
     "sum_r_net": 4.86,
     "net_inr": 4643.16
    },
    "2023-10": {
     "trades": 5,
     "sum_r_net": 0.413,
     "net_inr": 388.25
    },
    "2023-11": {
     "trades": 5,
     "sum_r_net": 4.732,
     "net_inr": 4553.53
    },
    "2023-12": {
     "trades": 8,
     "sum_r_net": 25.542,
     "net_inr": 24934.15
    },
    "2024-01": {
     "trades": 3,
     "sum_r_net": 2.282,
     "net_inr": 2255.26
    },
    "2024-02": {
     "trades": 7,
     "sum_r_net": 15.866,
     "net_inr": 16458.31
    },
    "2024-03": {
     "trades": 10,
     "sum_r_net": 9.842,
     "net_inr": 9170.43
    },
    "2024-04": {
     "trades": 5,
     "sum_r_net": 2.405,
     "net_inr": 2400.8
    },
    "2024-05": {
     "trades": 4,
     "sum_r_net": 7.885,
     "net_inr": 7849.77
    },
    "2024-06": {
     "trades": 4,
     "sum_r_net": 0.673,
     "net_inr": 488.36
    },
    "2024-07": {
     "trades": 4,
     "sum_r_net": -1.866,
     "net_inr": -1851.0
    },
    "2024-08": {
     "trades": 5,
     "sum_r_net": 6.271,
     "net_inr": 6229.46
    },
    "2024-09": {
     "trades": 3,
     "sum_r_net": 2.515,
     "net_inr": 2971.59
    },
    "2024-10": {
     "trades": 5,
     "sum_r_net": 3.707,
     "net_inr": 3957.61
    },
    "2024-11": {
     "trades": 7,
     "sum_r_net": 3.438,
     "net_inr": 3620.84
    },
    "2024-12": {
     "trades": 5,
     "sum_r_net": -3.306,
     "net_inr": -3153.04
    },
    "2025-01": {
     "trades": 6,
     "sum_r_net": -3.51,
     "net_inr": -3467.97
    },
    "2025-02": {
     "trades": 7,
     "sum_r_net": -7.653,
     "net_inr": -7377.94
    },
    "2025-03": {
     "trades": 9,
     "sum_r_net": -21.073,
     "net_inr": -19290.2
    },
    "2025-04": {
     "trades": 5,
     "sum_r_net": 4.468,
     "net_inr": 4371.09
    },
    "2025-05": {
     "trades": 7,
     "sum_r_net": 6.997,
     "net_inr": 6907.83
    },
    "2025-06": {
     "trades": 8,
     "sum_r_net": 2.788,
     "net_inr": 2251.09
    },
    "2025-07": {
     "trades": 5,
     "sum_r_net": 8.425,
     "net_inr": 7566.62
    },
    "2025-08": {
     "trades": 4,
     "sum_r_net": -0.998,
     "net_inr": -979.77
    },
    "2025-09": {
     "trades": 7,
     "sum_r_net": 1.214,
     "net_inr": 418.95
    },
    "2025-10": {
     "trades": 18,
     "sum_r_net": 12.51,
     "net_inr": 12230.4
    }
   }
  }
 },
 "bootstrap": {
  "mean": 1.0013,
  "lower": 0.6125,
  "upper": 1.4234,
  "p_le_0": 0.0,
  "blocks": 63
 },
 "stress_costs": {
  "trades": 346,
  "win_rate": 0.552,
  "avg_r": 1.041,
  "avg_r_net": 0.9616,
  "sum_r_net": 332.7,
  "profit_factor": 3.005,
  "max_drawdown_r": 39.39,
  "net_inr": 319851.96,
  "costs_inr": 25957.4,
  "avg_hold_days": 78.9,
  "data_ended": 14,
  "by_year": {
   "2020": {
    "trades": 36,
    "avg_r_net": 3.412
   },
   "2021": {
    "trades": 53,
    "avg_r_net": 1.7688
   },
   "2022": {
    "trades": 64,
    "avg_r_net": 0.6356
   },
   "2023": {
    "trades": 69,
    "avg_r_net": 0.8617
   },
   "2024": {
    "trades": 61,
    "avg_r_net": 0.1312
   },
   "2025": {
    "trades": 63,
    "avg_r_net": 0.1268
   }
  }
 },
 "stress_slippage": {
  "trades": 346,
  "win_rate": 0.5636,
  "avg_r": 1.0256,
  "avg_r_net": 0.9859,
  "sum_r_net": 341.11,
  "profit_factor": 3.104,
  "max_drawdown_r": 38.67,
  "net_inr": 327191.13,
  "costs_inr": 12972.75,
  "avg_hold_days": 78.9,
  "data_ended": 14,
  "by_year": {
   "2020": {
    "trades": 36,
    "avg_r_net": 3.4353
   },
   "2021": {
    "trades": 53,
    "avg_r_net": 1.7923
   },
   "2022": {
    "trades": 64,
    "avg_r_net": 0.6599
   },
   "2023": {
    "trades": 69,
    "avg_r_net": 0.8861
   },
   "2024": {
    "trades": 61,
    "avg_r_net": 0.1555
   },
   "2025": {
    "trades": 63,
    "avg_r_net": 0.1521
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 346,
  "win_rate": 0.5549,
  "avg_r": 1.0035,
  "avg_r_net": 0.9638,
  "sum_r_net": 333.47,
  "profit_factor": 3.023,
  "max_drawdown_r": 39.17,
  "net_inr": 320000.46,
  "costs_inr": 12957.94,
  "avg_hold_days": 78.9,
  "data_ended": 14,
  "by_year": {
   "2020": {
    "trades": 36,
    "avg_r_net": 3.4084
   },
   "2021": {
    "trades": 53,
    "avg_r_net": 1.7687
   },
   "2022": {
    "trades": 64,
    "avg_r_net": 0.6384
   },
   "2023": {
    "trades": 69,
    "avg_r_net": 0.8642
   },
   "2024": {
    "trades": 61,
    "avg_r_net": 0.1351
   },
   "2025": {
    "trades": 63,
    "avg_r_net": 0.1318
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "base",
   "2022": "top=10",
   "2023": "base",
   "2024": "base",
   "2025": "base"
  },
  "oos": {
   "trades": 293,
   "win_rate": 0.5461,
   "avg_r": 0.7152,
   "avg_r_net": 0.6758,
   "sum_r_net": 198.0,
   "profit_factor": 2.322,
   "max_drawdown_r": 38.31,
   "net_inr": 188567.06,
   "costs_inr": 10871.32,
   "avg_hold_days": 73.4,
   "data_ended": 14,
   "by_year": {
    "2021": {
     "trades": 53,
     "avg_r_net": 1.8093
    },
    "2022": {
     "trades": 47,
     "avg_r_net": 0.4058
    },
    "2023": {
     "trades": 69,
     "avg_r_net": 0.9012
    },
    "2024": {
     "trades": 61,
     "avg_r_net": 0.17
    },
    "2025": {
     "trades": 63,
     "avg_r_net": 0.1664
    }
   }
  },
  "base_by_year": {
   "2021": 1.8093,
   "2022": 0.6746,
   "2023": 0.9012,
   "2024": 0.17,
   "2025": 0.1664
  }
 },
 "sensitivity": {
  "base": 1.0013,
  "top=10": 0.9662,
  "top=10,weighting=inverse_vol": 0.9662,
  "weighting=inverse_vol": 1.0013,
  "top=20": 0.9748,
  "top=20,weighting=inverse_vol": 0.9748,
  "regime_filter=True,top=10": 0.8957,
  "regime_filter=True,top=10,weighting=inverse_vol": 0.8957,
  "regime_filter=True": 0.8935,
  "regime_filter=True,weighting=inverse_vol": 0.8935,
  "regime_filter=True,top=20": 0.8463,
  "regime_filter=True,top=20,weighting=inverse_vol": 0.8463
 },
 "pbo": {
  "pbo": 0.754,
  "splits": 252,
  "median_logit": -0.9985,
  "single": 0.754,
  "distribution": {
   "median": 0.754,
   "share_le_030": 0.017,
   "min": 0.2857,
   "max": 0.9841,
   "n": 117
  },
  "rule": "median over the evaluation set"
 },
 "halves": {
  "top100": 0.7014,
  "next100": 1.2126
 },
 "top5_symbols": [
  "DIXON",
  "RAMASTEEL",
  "ADANIGREEN",
  "TATAELXSI",
  "MAZDOCK"
 ],
 "suspect_windows": {
  "trades_dropped": 3,
  "their_avg_r_net": 0.9392,
  "avg_r_net_if_kept": 1.0008
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 12 variants were run for this strategy (the trials PBO accounts for).
