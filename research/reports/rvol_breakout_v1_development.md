# rvol_breakout@1: development stage

Experiment E00015, 2026-11-03. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 3416 | yes |
| average net R | > 0.0 | -0.0248 | **no** |
| profit factor (net) | >= 1.1 | 0.957 | **no** |

```json
{
 "trades": 3416,
 "win_rate": 0.4075,
 "avg_r": 0.0389,
 "avg_r_net": -0.0248,
 "sum_r_net": -84.78,
 "profit_factor": 0.957,
 "max_drawdown_r": 215.91,
 "net_inr": -85154.54,
 "costs_inr": 211717.87,
 "avg_hold_days": 7.7,
 "data_ended": 1,
 "by_year": {
  "2020": {
   "trades": 417,
   "avg_r_net": 0.0107
  },
  "2021": {
   "trades": 700,
   "avg_r_net": 0.1361
  },
  "2022": {
   "trades": 546,
   "avg_r_net": -0.1125
  },
  "2023": {
   "trades": 761,
   "avg_r_net": 0.0334
  },
  "2024": {
   "trades": 620,
   "avg_r_net": -0.1016
  },
  "2025": {
   "trades": 372,
   "avg_r_net": -0.2299
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
