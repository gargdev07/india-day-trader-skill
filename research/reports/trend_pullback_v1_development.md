# trend_pullback@1: development stage

Experiment E00018, 2026-11-03. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 314 | yes |
| average net R | > 0.0 | 0.1408 | yes |
| profit factor (net) | >= 1.1 | 1.457 | yes |

```json
{
 "trades": 314,
 "win_rate": 0.5382,
 "avg_r": 0.1977,
 "avg_r_net": 0.1408,
 "sum_r_net": 44.2,
 "profit_factor": 1.457,
 "max_drawdown_r": 17.29,
 "net_inr": 44909.27,
 "costs_inr": 15492.19,
 "avg_hold_days": 11.9,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 26,
   "avg_r_net": 0.4419
  },
  "2021": {
   "trades": 82,
   "avg_r_net": 0.0627
  },
  "2022": {
   "trades": 39,
   "avg_r_net": -0.1556
  },
  "2023": {
   "trades": 54,
   "avg_r_net": 0.1819
  },
  "2024": {
   "trades": 83,
   "avg_r_net": 0.2053
  },
  "2025": {
   "trades": 30,
   "avg_r_net": 0.2256
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
