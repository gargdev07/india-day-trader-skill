# reclaim_ma20@1: reference stage

Experiment E00007, 2026-11-03. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 11941 | yes |
| average net R | > 0.0 | -0.0333 | **no** |
| profit factor (net) | >= 1.1 | 0.919 | **no** |

```json
{
 "trades": 11941,
 "win_rate": 0.4552,
 "avg_r": 0.0442,
 "avg_r_net": -0.0333,
 "sum_r_net": -397.44,
 "profit_factor": 0.919,
 "max_drawdown_r": 590.01,
 "net_inr": -216878.78,
 "costs_inr": 793668.57,
 "avg_hold_days": 5.0,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 1152,
   "avg_r_net": 0.0779
  },
  "2021": {
   "trades": 2225,
   "avg_r_net": -0.024
  },
  "2022": {
   "trades": 2115,
   "avg_r_net": -0.1005
  },
  "2023": {
   "trades": 2160,
   "avg_r_net": 0.0326
  },
  "2024": {
   "trades": 2275,
   "avg_r_net": -0.0364
  },
  "2025": {
   "trades": 2014,
   "avg_r_net": -0.1037
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
