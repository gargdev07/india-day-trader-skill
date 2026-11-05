# opt_monthly_condor@1: development stage

Experiment E00028, 2026-11-05. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 128 | yes |
| average net R | > 0.0 | -0.0506 | **no** |
| profit factor (net) | >= 1.1 | 0.742 | **no** |

```json
{
 "trades": 128,
 "win_rate": 0.7188,
 "avg_r": -0.0241,
 "avg_r_net": -0.0506,
 "sum_r_net": -6.48,
 "profit_factor": 0.742,
 "max_drawdown_r": 9.34,
 "net_inr": -39139.72,
 "costs_inr": 26754.01,
 "avg_hold_days": 18.9,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 14,
   "avg_r_net": -0.0929
  },
  "2021": {
   "trades": 24,
   "avg_r_net": -0.0417
  },
  "2022": {
   "trades": 24,
   "avg_r_net": -0.131
  },
  "2023": {
   "trades": 23,
   "avg_r_net": -0.0922
  },
  "2024": {
   "trades": 23,
   "avg_r_net": 0.1133
  },
  "2025": {
   "trades": 20,
   "avg_r_net": -0.076
  }
 },
 "unfilled_attempts": 13,
 "stale_legs": 0
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
