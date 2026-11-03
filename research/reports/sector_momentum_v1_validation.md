# sector_momentum@1: validation stage

Experiment E00017, 2026-11-03. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| bootstrap lower 5 % | > 0 | -0.0566 | **no** |
| costs x2.0 | avg net R > 0 | 0.0515 | yes |
| slippage 10.0 bps | avg net R > 0 | 0.0739 | yes |
| walk-forward out of sample | avg net R > 0 | 0.1155 | yes |
| positive years (base rules) | >= 3 of 5 | 3 | yes |
| parameter neighbours positive | >= 70 % | 89 % | yes |
| PBO (CSCV) | <= 0.3 | 0.4048 | **no** |
| both universe halves | avg net R > 0 | {'top100': 0.1861, 'next100': -0.0126} | **no** |
| without the 5 best stocks | avg net R > 0 | -0.0174 | **no** |

```json
{
 "base": {
  "trades": 266,
  "win_rate": 0.4624,
  "avg_r": 0.122,
  "avg_r_net": 0.0867,
  "sum_r_net": 23.07,
  "profit_factor": 1.222,
  "max_drawdown_r": 19.84,
  "net_inr": 22751.58,
  "costs_inr": 8892.95,
  "avg_hold_days": 24.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 25,
    "avg_r_net": 0.405
   },
   "2021": {
    "trades": 59,
    "avg_r_net": 0.2833
   },
   "2022": {
    "trades": 39,
    "avg_r_net": 0.0878
   },
   "2023": {
    "trades": 60,
    "avg_r_net": 0.1407
   },
   "2024": {
    "trades": 61,
    "avg_r_net": -0.1697
   },
   "2025": {
    "trades": 22,
    "avg_r_net": -0.2402
   }
  }
 },
 "bootstrap": {
  "mean": 0.0867,
  "lower": -0.0566,
  "upper": 0.2299,
  "p_le_0": 0.1592,
  "blocks": 53
 },
 "stress_costs": {
  "trades": 266,
  "win_rate": 0.4436,
  "avg_r": 0.122,
  "avg_r_net": 0.0515,
  "sum_r_net": 13.69,
  "profit_factor": 1.126,
  "max_drawdown_r": 22.38,
  "net_inr": 13858.63,
  "costs_inr": 17785.9,
  "avg_hold_days": 24.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 25,
    "avg_r_net": 0.3693
   },
   "2021": {
    "trades": 59,
    "avg_r_net": 0.2493
   },
   "2022": {
    "trades": 39,
    "avg_r_net": 0.0506
   },
   "2023": {
    "trades": 60,
    "avg_r_net": 0.1038
   },
   "2024": {
    "trades": 61,
    "avg_r_net": -0.2023
   },
   "2025": {
    "trades": 22,
    "avg_r_net": -0.2779
   }
  }
 },
 "stress_slippage": {
  "trades": 266,
  "win_rate": 0.4511,
  "avg_r": 0.1091,
  "avg_r_net": 0.0739,
  "sum_r_net": 19.66,
  "profit_factor": 1.188,
  "max_drawdown_r": 20.57,
  "net_inr": 20011.19,
  "costs_inr": 8849.84,
  "avg_hold_days": 24.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 25,
    "avg_r_net": 0.3901
   },
   "2021": {
    "trades": 59,
    "avg_r_net": 0.2704
   },
   "2022": {
    "trades": 39,
    "avg_r_net": 0.0732
   },
   "2023": {
    "trades": 60,
    "avg_r_net": 0.1264
   },
   "2024": {
    "trades": 61,
    "avg_r_net": -0.18
   },
   "2025": {
    "trades": 22,
    "avg_r_net": -0.2504
   }
  }
 },
 "info_slippage_20bps": {
  "trades": 266,
  "win_rate": 0.4436,
  "avg_r": 0.0909,
  "avg_r_net": 0.0559,
  "sum_r_net": 14.86,
  "profit_factor": 1.14,
  "max_drawdown_r": 21.6,
  "net_inr": 16071.1,
  "costs_inr": 8800.28,
  "avg_hold_days": 24.6,
  "data_ended": 0,
  "by_year": {
   "2020": {
    "trades": 25,
    "avg_r_net": 0.3688
   },
   "2021": {
    "trades": 59,
    "avg_r_net": 0.2523
   },
   "2022": {
    "trades": 39,
    "avg_r_net": 0.0533
   },
   "2023": {
    "trades": 60,
    "avg_r_net": 0.1062
   },
   "2024": {
    "trades": 61,
    "avg_r_net": -0.1943
   },
   "2025": {
    "trades": 22,
    "avg_r_net": -0.2656
   }
  }
 },
 "walk_forward": {
  "chosen": {
   "2021": "lookback=126,top_industries=3",
   "2022": "lookback=126",
   "2023": "lookback=126",
   "2024": "lookback=126,top_industries=3",
   "2025": "lookback=126"
  },
  "oos": {
   "trades": 305,
   "win_rate": 0.5115,
   "avg_r": 0.1511,
   "avg_r_net": 0.1155,
   "sum_r_net": 35.23,
   "profit_factor": 1.296,
   "max_drawdown_r": 20.28,
   "net_inr": 34331.45,
   "costs_inr": 10248.64,
   "avg_hold_days": 24.3,
   "data_ended": 0,
   "by_year": {
    "2021": {
     "trades": 93,
     "avg_r_net": 0.1909
    },
    "2022": {
     "trades": 34,
     "avg_r_net": 0.1188
    },
    "2023": {
     "trades": 61,
     "avg_r_net": 0.2432
    },
    "2024": {
     "trades": 94,
     "avg_r_net": -0.0036
    },
    "2025": {
     "trades": 23,
     "avg_r_net": -0.0458
    }
   }
  },
  "base_by_year": {
   "2021": 0.2833,
   "2022": 0.0878,
   "2023": 0.1407,
   "2024": -0.1697,
   "2025": -0.2402
  }
 },
 "sensitivity": {
  "base": 0.0867,
  "lookback=42,top_industries=1": 0.0789,
  "lookback=42": 0.1103,
  "lookback=42,top_industries=3": 0.0815,
  "top_industries=1": -0.0147,
  "top_industries=3": 0.0145,
  "lookback=126,top_industries=1": 0.1852,
  "lookback=126": 0.2069,
  "lookback=126,top_industries=3": 0.1708
 },
 "pbo": {
  "pbo": 0.4048,
  "splits": 252,
  "median_logit": 0.4055
 },
 "halves": {
  "top100": 0.1861,
  "next100": -0.0126
 },
 "top5_symbols": [
  "ADANIPOWER",
  "DLF",
  "ADANIENT",
  "TATASTEEL",
  "ADANIGREEN"
 ],
 "suspect_windows": {
  "trades_dropped": 0,
  "their_avg_r_net": null,
  "avg_r_net_if_kept": 0.0867
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- 9 variants were run for this strategy (the trials PBO accounts for).
