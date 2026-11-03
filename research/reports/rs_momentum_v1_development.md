# rs_momentum@1: development stage

Experiment E00013, 2026-11-03. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 100 | 491 | yes |
| average net R | > 0.0 | 0.1084 | yes |
| profit factor (net) | >= 1.1 | 1.308 | yes |

```json
{
 "trades": 491,
 "win_rate": 0.4888,
 "avg_r": 0.1407,
 "avg_r_net": 0.1084,
 "sum_r_net": 53.2,
 "profit_factor": 1.308,
 "max_drawdown_r": 16.02,
 "net_inr": 52826.19,
 "costs_inr": 15013.42,
 "avg_hold_days": 25.6,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 50,
   "avg_r_net": 0.2481
  },
  "2021": {
   "trades": 111,
   "avg_r_net": 0.1837
  },
  "2022": {
   "trades": 67,
   "avg_r_net": -0.0232
  },
  "2023": {
   "trades": 108,
   "avg_r_net": 0.2677
  },
  "2024": {
   "trades": 114,
   "avg_r_net": -0.0016
  },
  "2025": {
   "trades": 41,
   "avg_r_net": -0.165
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
