# fut_turn_of_month@1: validation stage

Experiment E00025, 2026-11-05. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | -0.0142 | **no** |
| costs x2.0 | avg net R > 0 | 0.1449 | yes |
| slippage 5.0 bps | avg net R > 0 | 0.1255 | yes |
| walk-forward out of sample | avg net R > 0 | 0.0926 | yes |
| positive years (base rules) | >= 3 of 5 | 3 | yes |
| parameter neighbours positive | >= 70 % | 100 % | yes |
| PBO (CSCV) | <= 0.3 | 0.5794 | **no** |
| NIFTY and BANKNIFTY | avg net R > 0 | {'NIFTY': 0.1442, 'BANKNIFTY': 0.1688} | yes |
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
  "max_drawdown_r": 8.36,
  "net_inr": 231322.5,
  "costs_inr": 23629.82,
  "avg_hold_days": 6.8,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 12,
    "avg_r_net": 0.3137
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
    "avg_r_net": -0.0903
   },
   "2025": {
    "trades": 18,
    "avg_r_net": -0.1812
   }
  }
 },
 "bootstrap": {
  "mean": 0.1565,
  "lower": -0.0142,
  "upper": 0.3329,
  "p_le_0": 0.067,
  "blocks": 55
 },
 "stress_costs": {
  "trades": 114,
  "win_rate": 0.5526,
  "avg_r": 0.1681,
  "avg_r_net": 0.1449,
  "sum_r_net": 16.52,
  "profit_factor": 1.49,
  "max_drawdown_r": 8.85,
  "net_inr": 207692.68,
  "costs_inr": 47259.64,
  "avg_hold_days": 6.8,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 12,
    "avg_r_net": 0.3062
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
    "avg_r_net": -0.1957
   }
  }
 },
 "stress_slippage": {
  "trades": 114,
  "win_rate": 0.5439,
  "avg_r": 0.1369,
  "avg_r_net": 0.1255,
  "sum_r_net": 14.3,
  "profit_factor": 1.419,
  "max_drawdown_r": 9.22,
  "net_inr": 173443.92,
  "costs_inr": 23626.18,
  "avg_hold_days": 6.8,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 12,
    "avg_r_net": 0.2862
   },
   "2021": {
    "trades": 22,
    "avg_r_net": 0.1399
   },
   "2022": {
    "trades": 20,
    "avg_r_net": 0.3735
   },
   "2023": {
    "trades": 20,
    "avg_r_net": 0.3304
   },
   "2024": {
    "trades": 22,
    "avg_r_net": -0.1164
   },
   "2025": {
    "trades": 18,
    "avg_r_net": -0.2069
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 114,
  "win_rate": 0.5175,
  "avg_r": 0.087,
  "avg_r_net": 0.0758,
  "sum_r_net": 8.64,
  "profit_factor": 1.241,
  "max_drawdown_r": 10.65,
  "net_inr": 76979.78,
  "costs_inr": 23620.12,
  "avg_hold_days": 6.8,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 12,
    "avg_r_net": 0.2419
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
    "avg_r_net": 0.2589
   },
   "2024": {
    "trades": 22,
    "avg_r_net": -0.1584
   },
   "2025": {
    "trades": 18,
    "avg_r_net": -0.2481
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "base",
   "2022": "days_after=4,days_before=2",
   "2023": "days_before=2",
   "2024": "days_before=2",
   "2025": "days_before=4"
  },
  "oos": {
   "trades": 112,
   "win_rate": 0.5357,
   "avg_r": 0.1047,
   "avg_r_net": 0.0926,
   "sum_r_net": 10.37,
   "profit_factor": 1.278,
   "max_drawdown_r": 12.23,
   "net_inr": -13494.57,
   "costs_inr": 23364.96,
   "avg_hold_days": 6.2,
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
     "avg_r_net": 0.5115
    },
    "2024": {
     "trades": 24,
     "avg_r_net": -0.1685
    },
    "2025": {
     "trades": 18,
     "avg_r_net": -0.339
    }
   }
  },
  "base_by_year": {
   "2021": 0.1693,
   "2022": 0.4044,
   "2023": 0.3757,
   "2024": -0.0903,
   "2025": -0.1812
  }
 },
 "sensitivity": {
  "base": 0.1565,
  "days_after=2,days_before=2": 0.1801,
  "days_after=2": 0.1029,
  "days_after=2,days_before=4": 0.1275,
  "days_before=2": 0.2456,
  "days_before=4": 0.1876,
  "days_after=4,days_before=2": 0.2131,
  "days_after=4": 0.1023,
  "days_after=4,days_before=4": 0.1434
 },
 "pbo": {
  "pbo": 0.5794,
  "splits": 252,
  "median_logit": 0.0
 },
 "halves": {
  "NIFTY": 0.1442,
  "BANKNIFTY": 0.1688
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
