# trend_pullback@1: validation stage

Experiment E00019, 2026-11-03. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0203 | yes |
| costs x2.0 | avg net R > 0 | 0.0838 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.117 | yes |
| walk-forward out of sample | avg net R > 0 | 0.0458 | yes |
| positive years (base rules) | >= 3 of 5 | 4 | yes |
| parameter neighbours positive | >= 70 % | 89 % | yes |
| PBO (CSCV) | <= 0.3 | 0.6944 | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.094, 'next100': 0.1912} | yes |
| without the 5 best stocks | avg net R > 0 | 0.0922 | yes |

```json
{
 "base": {
  "trades": 314,
  "win_rate": 0.5382,
  "avg_r": 0.1977,
  "avg_r_net": 0.1408,
  "sum_r_net": 44.2,
  "profit_factor": 1.457,
  "max_drawdown_r": 17.29,
  "net_inr": 44909.27,
  "costs_inr": 15492.19,
  "avg_hold_days": 11.9,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 26,
    "avg_r_net": 0.4419
   },
   "2021": {
    "trades": 82,
    "avg_r_net": 0.0627
   },
   "2022": {
    "trades": 39,
    "avg_r_net": -0.1556
   },
   "2023": {
    "trades": 54,
    "avg_r_net": 0.1819
   },
   "2024": {
    "trades": 83,
    "avg_r_net": 0.2053
   },
   "2025": {
    "trades": 30,
    "avg_r_net": 0.2256
   }
  }
 },
 "bootstrap": {
  "mean": 0.1408,
  "lower": 0.0203,
  "upper": 0.2475,
  "p_le_0": 0.0274,
  "blocks": 55
 },
 "stress_costs": {
  "trades": 314,
  "win_rate": 0.5255,
  "avg_r": 0.1977,
  "avg_r_net": 0.0838,
  "sum_r_net": 26.33,
  "profit_factor": 1.248,
  "max_drawdown_r": 23.28,
  "net_inr": 29417.08,
  "costs_inr": 30984.38,
  "avg_hold_days": 11.9,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 26,
    "avg_r_net": 0.3949
   },
   "2021": {
    "trades": 82,
    "avg_r_net": 0.0148
   },
   "2022": {
    "trades": 39,
    "avg_r_net": -0.2414
   },
   "2023": {
    "trades": 54,
    "avg_r_net": 0.1246
   },
   "2024": {
    "trades": 83,
    "avg_r_net": 0.1527
   },
   "2025": {
    "trades": 30,
    "avg_r_net": 0.162
   }
  }
 },
 "stress_slippage": {
  "trades": 314,
  "win_rate": 0.5382,
  "avg_r": 0.172,
  "avg_r_net": 0.117,
  "sum_r_net": 36.74,
  "profit_factor": 1.371,
  "max_drawdown_r": 19.02,
  "net_inr": 37610.89,
  "costs_inr": 15314.26,
  "avg_hold_days": 11.9,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 26,
    "avg_r_net": 0.4172
   },
   "2021": {
    "trades": 82,
    "avg_r_net": 0.0423
   },
   "2022": {
    "trades": 39,
    "avg_r_net": -0.1747
   },
   "2023": {
    "trades": 54,
    "avg_r_net": 0.1545
   },
   "2024": {
    "trades": 83,
    "avg_r_net": 0.183
   },
   "2025": {
    "trades": 30,
    "avg_r_net": 0.1904
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 314,
  "win_rate": 0.5159,
  "avg_r": 0.1375,
  "avg_r_net": 0.0844,
  "sum_r_net": 26.51,
  "profit_factor": 1.26,
  "max_drawdown_r": 21.36,
  "net_inr": 27427.37,
  "costs_inr": 15156.15,
  "avg_hold_days": 11.9,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 26,
    "avg_r_net": 0.3834
   },
   "2021": {
    "trades": 82,
    "avg_r_net": 0.0136
   },
   "2022": {
    "trades": 39,
    "avg_r_net": -0.1996
   },
   "2023": {
    "trades": 54,
    "avg_r_net": 0.1167
   },
   "2024": {
    "trades": 83,
    "avg_r_net": 0.1522
   },
   "2025": {
    "trades": 30,
    "avg_r_net": 0.1426
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "atr_stop=2.5,rsi_level=45.0",
   "2022": "atr_stop=1.5",
   "2023": "atr_stop=1.5",
   "2024": "atr_stop=2.5",
   "2025": "base"
  },
  "oos": {
   "trades": 695,
   "win_rate": 0.4935,
   "avg_r": 0.1007,
   "avg_r_net": 0.0458,
   "sum_r_net": 31.83,
   "profit_factor": 1.142,
   "max_drawdown_r": 32.69,
   "net_inr": 37906.28,
   "costs_inr": 32764.66,
   "avg_hold_days": 11.9,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 491,
     "avg_r_net": 0.0328
    },
    "2022": {
     "trades": 39,
     "avg_r_net": -0.1567
    },
    "2023": {
     "trades": 54,
     "avg_r_net": 0.125
    },
    "2024": {
     "trades": 81,
     "avg_r_net": 0.1029
    },
    "2025": {
     "trades": 30,
     "avg_r_net": 0.2256
    }
   }
  },
  "base_by_year": {
   "2021": 0.0627,
   "2022": -0.1556,
   "2023": 0.1819,
   "2024": 0.2053,
   "2025": 0.2256
  }
 },
 "sensitivity": {
  "base": 0.1408,
  "atr_stop=1.5,rsi_level=35.0": 0.0358,
  "atr_stop=1.5": 0.1358,
  "atr_stop=1.5,rsi_level=45.0": -0.0052,
  "rsi_level=35.0": 0.0695,
  "rsi_level=45.0": 0.0113,
  "atr_stop=2.5,rsi_level=35.0": 0.0404,
  "atr_stop=2.5": 0.1136,
  "atr_stop=2.5,rsi_level=45.0": 0.0155
 },
 "pbo": {
  "pbo": 0.6944,
  "splits": 252,
  "median_logit": -0.4055
 },
 "halves": {
  "top100": 0.094,
  "next100": 0.1912
 },
 "top5_symbols": [
  "RAMASTEEL",
  "TITAN",
  "AMBUJACEM",
  "APOLLOHOSP",
  "BAJAJFINSV"
 ],
 "suspect_windows": {
  "trades_dropped": 0,
  "their_avg_r_net": null,
  "avg_r_net_if_kept": 0.1408
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
