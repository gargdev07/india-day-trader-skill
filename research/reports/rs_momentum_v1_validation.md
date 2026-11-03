# rs_momentum@1: validation stage

Experiment E00014, 2026-11-03. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0132 | yes |
| costs x2.0 | avg net R > 0 | 0.0761 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.0974 | yes |
| walk-forward out of sample | avg net R > 0 | 0.1754 | yes |
| positive years (base rules) | >= 3 of 5 | 2 | **no** |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.2183 | yes |
| both universe halves | avg net R > 0 | {'top100': 0.1464, 'next100': 0.0754} | yes |
| without the 5 best stocks | avg net R > 0 | 0.0428 | yes |

```json
{
 "base": {
  "trades": 491,
  "win_rate": 0.4888,
  "avg_r": 0.1407,
  "avg_r_net": 0.1084,
  "sum_r_net": 53.2,
  "profit_factor": 1.308,
  "max_drawdown_r": 16.02,
  "net_inr": 52826.19,
  "costs_inr": 15013.42,
  "avg_hold_days": 25.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.2481
   },
   "2021": {
    "trades": 111,
    "avg_r_net": 0.1837
   },
   "2022": {
    "trades": 67,
    "avg_r_net": -0.0232
   },
   "2023": {
    "trades": 108,
    "avg_r_net": 0.2677
   },
   "2024": {
    "trades": 114,
    "avg_r_net": -0.0016
   },
   "2025": {
    "trades": 41,
    "avg_r_net": -0.165
   }
  }
 },
 "bootstrap": {
  "mean": 0.1084,
  "lower": 0.0132,
  "upper": 0.2027,
  "p_le_0": 0.0312,
  "blocks": 57
 },
 "stress_costs": {
  "trades": 491,
  "win_rate": 0.4827,
  "avg_r": 0.1407,
  "avg_r_net": 0.0761,
  "sum_r_net": 37.35,
  "profit_factor": 1.207,
  "max_drawdown_r": 20.2,
  "net_inr": 37812.77,
  "costs_inr": 30026.84,
  "avg_hold_days": 25.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.2168
   },
   "2021": {
    "trades": 111,
    "avg_r_net": 0.1524
   },
   "2022": {
    "trades": 67,
    "avg_r_net": -0.0566
   },
   "2023": {
    "trades": 108,
    "avg_r_net": 0.2348
   },
   "2024": {
    "trades": 114,
    "avg_r_net": -0.0323
   },
   "2025": {
    "trades": 41,
    "avg_r_net": -0.202
   }
  }
 },
 "stress_slippage": {
  "trades": 491,
  "win_rate": 0.4868,
  "avg_r": 0.1296,
  "avg_r_net": 0.0974,
  "sum_r_net": 47.84,
  "profit_factor": 1.274,
  "max_drawdown_r": 17.29,
  "net_inr": 48329.32,
  "costs_inr": 14965.57,
  "avg_hold_days": 25.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.2379
   },
   "2021": {
    "trades": 111,
    "avg_r_net": 0.1734
   },
   "2022": {
    "trades": 67,
    "avg_r_net": -0.0344
   },
   "2023": {
    "trades": 108,
    "avg_r_net": 0.2553
   },
   "2024": {
    "trades": 114,
    "avg_r_net": -0.0118
   },
   "2025": {
    "trades": 41,
    "avg_r_net": -0.176
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 491,
  "win_rate": 0.4847,
  "avg_r": 0.1141,
  "avg_r_net": 0.082,
  "sum_r_net": 40.28,
  "profit_factor": 1.228,
  "max_drawdown_r": 19.08,
  "net_inr": 41463.97,
  "costs_inr": 14898.72,
  "avg_hold_days": 25.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 50,
    "avg_r_net": 0.2231
   },
   "2021": {
    "trades": 111,
    "avg_r_net": 0.1589
   },
   "2022": {
    "trades": 67,
    "avg_r_net": -0.0503
   },
   "2023": {
    "trades": 108,
    "avg_r_net": 0.2378
   },
   "2024": {
    "trades": 114,
    "avg_r_net": -0.026
   },
   "2025": {
    "trades": 41,
    "avg_r_net": -0.1916
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "lookback=126",
   "2022": "lookback=126,top=5",
   "2023": "lookback=126,top=5",
   "2024": "lookback=126,top=5",
   "2025": "lookback=126,top=5"
  },
  "oos": {
   "trades": 270,
   "win_rate": 0.5037,
   "avg_r": 0.2072,
   "avg_r_net": 0.1754,
   "sum_r_net": 47.36,
   "profit_factor": 1.494,
   "max_drawdown_r": 9.74,
   "net_inr": 45983.26,
   "costs_inr": 8101.14,
   "avg_hold_days": 25.1,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 110,
     "avg_r_net": 0.1868
    },
    "2022": {
     "trades": 32,
     "avg_r_net": -0.0679
    },
    "2023": {
     "trades": 54,
     "avg_r_net": 0.3464
    },
    "2024": {
     "trades": 55,
     "avg_r_net": 0.1646
    },
    "2025": {
     "trades": 19,
     "avg_r_net": 0.0648
    }
   }
  },
  "base_by_year": {
   "2021": 0.1837,
   "2022": -0.0232,
   "2023": 0.2677,
   "2024": -0.0016,
   "2025": -0.165
  }
 },
 "sensitivity": {
  "base": 0.1084,
  "lookback=42,top=5": 0.1557,
  "lookback=42": 0.0911,
  "lookback=42,top=15": 0.1289,
  "top=5": 0.1451,
  "top=15": 0.1349,
  "lookback=126,top=5": 0.2402,
  "lookback=126": 0.1646,
  "lookback=126,top=15": 0.1764
 },
 "pbo": {
  "pbo": 0.2183,
  "splits": 252,
  "median_logit": 2.1972
 },
 "halves": {
  "top100": 0.1464,
  "next100": 0.0754
 },
 "top5_symbols": [
  "BSE",
  "JINDALSAW",
  "MAZDOCK",
  "GRAPHITE",
  "ADANIPOWER"
 ],
 "suspect_windows": {
  "trades_dropped": 0,
  "their_avg_r_net": null,
  "avg_r_net_if_kept": 0.1084
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
