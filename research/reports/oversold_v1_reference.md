# oversold@1: reference stage

Experiment E00008, 2026-11-03. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 2635 | yes |
| average net R | > 0.0 | 0.0643 | yes |
| profit factor (net) | >= 1.1 | 1.178 | yes |

```json
{
 "trades": 2635,
 "win_rate": 0.5237,
 "avg_r": 0.1251,
 "avg_r_net": 0.0643,
 "sum_r_net": 169.4,
 "profit_factor": 1.178,
 "max_drawdown_r": 76.57,
 "net_inr": 170345.69,
 "costs_inr": 154998.08,
 "avg_hold_days": 4.9,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 86,
   "avg_r_net": 0.3768
  },
  "2021": {
   "trades": 316,
   "avg_r_net": 0.066
  },
  "2022": {
   "trades": 752,
   "avg_r_net": -0.0258
  },
  "2023": {
   "trades": 434,
   "avg_r_net": 0.0021
  },
  "2024": {
   "trades": 484,
   "avg_r_net": 0.0041
  },
  "2025": {
   "trades": 563,
   "avg_r_net": 0.2356
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
