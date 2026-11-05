# opt_straddle_low_iv@1: development stage

Experiment E00029, 2026-11-05. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 55 | **no** |
| average net R | > 0.0 | -0.0324 | **no** |
| profit factor (net) | >= 1.1 | 0.83 | **no** |

```json
{
 "trades": 55,
 "win_rate": 0.4182,
 "avg_r": -0.0262,
 "avg_r_net": -0.0324,
 "sum_r_net": -1.78,
 "profit_factor": 0.83,
 "max_drawdown_r": 4.2,
 "net_inr": -104721.73,
 "costs_inr": 7693.76,
 "avg_hold_days": 17.8,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 4,
   "avg_r_net": 0.2058
  },
  "2021": {
   "trades": 11,
   "avg_r_net": 0.046
  },
  "2022": {
   "trades": 14,
   "avg_r_net": -0.0134
  },
  "2023": {
   "trades": 6,
   "avg_r_net": 0.0204
  },
  "2024": {
   "trades": 14,
   "avg_r_net": -0.0738
  },
  "2025": {
   "trades": 6,
   "avg_r_net": -0.3351
  }
 },
 "unfilled_attempts": 0,
 "stale_legs": 0
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
