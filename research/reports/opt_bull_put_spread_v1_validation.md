# opt_bull_put_spread@1: validation stage

Experiment E00027, 2026-11-05. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | 0.0249 | yes |
| costs x2.0 | avg net R > 0 | 0.0385 | yes |
| slippage 200.0 bps | avg net R > 0 | 0.0418 | yes |
| walk-forward out of sample | avg net R > 0 | 0.0442 | yes |
| positive years (base rules) | >= 3 of 5 | 4 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.4087 | **no** |
| NIFTY and BANKNIFTY | avg net R > 0 | {'NIFTY': 0.0533, 'BANKNIFTY': 0.0484} | yes |
| without the 5 best trades | avg net R > 0 | 0.0421 | yes |

```json
{
 "base": {
  "trades": 103,
  "win_rate": 0.9029,
  "avg_r": 0.0633,
  "avg_r_net": 0.0509,
  "sum_r_net": 5.24,
  "profit_factor": 2.477,
  "max_drawdown_r": 1.06,
  "net_inr": 62433.21,
  "costs_inr": 10669.49,
  "avg_hold_days": 10.3,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 9,
    "avg_r_net": 0.099
   },
   "2021": {
    "trades": 23,
    "avg_r_net": 0.0648
   },
   "2022": {
    "trades": 17,
    "avg_r_net": 0.0326
   },
   "2023": {
    "trades": 20,
    "avg_r_net": 0.078
   },
   "2024": {
    "trades": 23,
    "avg_r_net": -0.0112
   },
   "2025": {
    "trades": 11,
    "avg_r_net": 0.0916
   }
  },
  "unfilled_attempts": 8,
  "stale_legs": 0
 },
 "bootstrap": {
  "mean": 0.0509,
  "lower": 0.0249,
  "upper": 0.0744,
  "p_le_0": 0.0014,
  "blocks": 55
 },
 "stress_costs": {
  "trades": 103,
  "win_rate": 0.9029,
  "avg_r": 0.0633,
  "avg_r_net": 0.0385,
  "sum_r_net": 3.97,
  "profit_factor": 2.074,
  "max_drawdown_r": 1.23,
  "net_inr": 51763.66,
  "costs_inr": 21338.98,
  "avg_hold_days": 10.3,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 9,
    "avg_r_net": 0.0886
   },
   "2021": {
    "trades": 23,
    "avg_r_net": 0.0527
   },
   "2022": {
    "trades": 17,
    "avg_r_net": 0.0207
   },
   "2023": {
    "trades": 20,
    "avg_r_net": 0.061
   },
   "2024": {
    "trades": 23,
    "avg_r_net": -0.0245
   },
   "2025": {
    "trades": 11,
    "avg_r_net": 0.0862
   }
  }
 },
 "stress_slippage": {
  "trades": 103,
  "win_rate": 0.9029,
  "avg_r": 0.0541,
  "avg_r_net": 0.0418,
  "sum_r_net": 4.31,
  "profit_factor": 2.116,
  "max_drawdown_r": 1.35,
  "net_inr": 54363.37,
  "costs_inr": 10658.06,
  "avg_hold_days": 10.7,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 9,
    "avg_r_net": 0.0948
   },
   "2021": {
    "trades": 23,
    "avg_r_net": 0.053
   },
   "2022": {
    "trades": 17,
    "avg_r_net": 0.0233
   },
   "2023": {
    "trades": 20,
    "avg_r_net": 0.0723
   },
   "2024": {
    "trades": 23,
    "avg_r_net": -0.0253
   },
   "2025": {
    "trades": 11,
    "avg_r_net": 0.0885
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 103,
  "win_rate": 0.8447,
  "avg_r": 0.0144,
  "avg_r_net": 0.0023,
  "sum_r_net": 0.23,
  "profit_factor": 1.038,
  "max_drawdown_r": 2.74,
  "net_inr": 11567.43,
  "costs_inr": 10693.39,
  "avg_hold_days": 10.8,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 9,
    "avg_r_net": 0.0765
   },
   "2021": {
    "trades": 23,
    "avg_r_net": 0.0291
   },
   "2022": {
    "trades": 17,
    "avg_r_net": 0.0081
   },
   "2023": {
    "trades": 20,
    "avg_r_net": 0.0244
   },
   "2024": {
    "trades": 23,
    "avg_r_net": -0.0962
   },
   "2025": {
    "trades": 11,
    "avg_r_net": 0.042
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "base",
   "2022": "wing_mult=1.75",
   "2023": "base",
   "2024": "base",
   "2025": "short_mult=0.75,wing_mult=1.75"
  },
  "oos": {
   "trades": 94,
   "win_rate": 0.8936,
   "avg_r": 0.0558,
   "avg_r_net": 0.0442,
   "sum_r_net": 4.16,
   "profit_factor": 2.095,
   "max_drawdown_r": 1.06,
   "net_inr": 78327.33,
   "costs_inr": 9778.74,
   "avg_hold_days": 10.2,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 23,
     "avg_r_net": 0.0648
    },
    "2022": {
     "trades": 17,
     "avg_r_net": 0.0112
    },
    "2023": {
     "trades": 20,
     "avg_r_net": 0.078
    },
    "2024": {
     "trades": 23,
     "avg_r_net": -0.0112
    },
    "2025": {
     "trades": 11,
     "avg_r_net": 0.1067
    }
   }
  },
  "base_by_year": {
   "2021": 0.0648,
   "2022": 0.0326,
   "2023": 0.078,
   "2024": -0.0112,
   "2025": 0.0916
  }
 },
 "sensitivity": {
  "base": 0.0509,
  "short_mult=0.75": 0.0441,
  "short_mult=0.75,wing_mult=1.75": 0.0576,
  "short_mult=0.75,wing_mult=2.0": 0.0507,
  "wing_mult=1.75": 0.0474,
  "wing_mult=2.0": 0.0383,
  "short_mult=1.25": 0.0279,
  "short_mult=1.25,wing_mult=1.75": 0.0341,
  "short_mult=1.25,wing_mult=2.0": 0.0242
 },
 "pbo": {
  "pbo": 0.4087,
  "splits": 252,
  "median_logit": 0.4055
 },
 "halves": {
  "NIFTY": 0.0533,
  "BANKNIFTY": 0.0484
 },
 "top5_symbols": [
  "BANKNIFTY 2021-04-01",
  "BANKNIFTY 2021-02-01",
  "BANKNIFTY 2021-04-29",
  "NIFTY 2025-07-31",
  "NIFTY 2023-01-27"
 ],
 "suspect_windows": {
  "trades_dropped": 0,
  "their_avg_r_net": null,
  "avg_r_net_if_kept": 0.0509
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
