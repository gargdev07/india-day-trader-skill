# opt_weekly_condor@1: development stage

Experiment E00030, 2026-11-05. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 518 | yes |
| average net R | > 0.0 | -0.0805 | **no** |
| profit factor (net) | >= 1.1 | 0.619 | **no** |

```json
{
 "trades": 518,
 "win_rate": 0.5405,
 "avg_r": -0.0241,
 "avg_r_net": -0.0805,
 "sum_r_net": -41.67,
 "profit_factor": 0.619,
 "max_drawdown_r": 42.71,
 "net_inr": -157517.0,
 "costs_inr": 102991.61,
 "avg_hold_days": 4.7,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 54,
   "avg_r_net": -0.1677
  },
  "2021": {
   "trades": 104,
   "avg_r_net": -0.0121
  },
  "2022": {
   "trades": 104,
   "avg_r_net": -0.0417
  },
  "2023": {
   "trades": 104,
   "avg_r_net": -0.1102
  },
  "2024": {
   "trades": 99,
   "avg_r_net": -0.1262
  },
  "2025": {
   "trades": 53,
   "avg_r_net": -0.0577
  }
 },
 "unfilled_attempts": 4,
 "stale_legs": 0
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
