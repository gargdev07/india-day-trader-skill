# fut_tsmom@1: development stage

Experiment E00023, 2026-11-05. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 126 | yes |
| average net R | > 0.0 | -0.3504 | **no** |
| profit factor (net) | >= 1.1 | 0.425 | **no** |

```json
{
 "trades": 126,
 "win_rate": 0.3254,
 "avg_r": -0.3381,
 "avg_r_net": -0.3504,
 "sum_r_net": -44.15,
 "profit_factor": 0.425,
 "max_drawdown_r": 44.21,
 "net_inr": -1385778.05,
 "costs_inr": 40650.42,
 "avg_hold_days": 21.9,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 10,
   "avg_r_net": -0.5238
  },
  "2021": {
   "trades": 24,
   "avg_r_net": 0.1167
  },
  "2022": {
   "trades": 24,
   "avg_r_net": -0.6879
  },
  "2023": {
   "trades": 24,
   "avg_r_net": -0.0757
  },
  "2024": {
   "trades": 24,
   "avg_r_net": -0.4975
  },
  "2025": {
   "trades": 20,
   "avg_r_net": -0.5725
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
