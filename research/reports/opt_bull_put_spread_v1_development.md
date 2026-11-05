# opt_bull_put_spread@1: development stage

Experiment E00026, 2026-11-05. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 103 | yes |
| average net R | > 0.0 | 0.0509 | yes |
| profit factor (net) | >= 1.1 | 2.477 | yes |

```json
{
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
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
