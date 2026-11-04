# fut_turn_of_month@1: development stage

Experiment E00024, 2026-11-05. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 114 | yes |
| average net R | > 0.0 | 0.1565 | yes |
| profit factor (net) | >= 1.1 | 1.539 | yes |

```json
{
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
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
