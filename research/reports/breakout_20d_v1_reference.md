# breakout_20d@1: reference stage

Experiment E00005, 2026-11-03. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 13734 | yes |
| average net R | > 0.0 | -0.0572 | **no** |
| profit factor (net) | >= 1.1 | 0.871 | **no** |

```json
{
 "trades": 13734,
 "win_rate": 0.4407,
 "avg_r": 0.0114,
 "avg_r_net": -0.0572,
 "sum_r_net": -785.02,
 "profit_factor": 0.871,
 "max_drawdown_r": 978.04,
 "net_inr": -750226.58,
 "costs_inr": 908388.05,
 "avg_hold_days": 4.7,
 "data_ended": 1,
 "by_year": {
  "2020": {
   "trades": 1579,
   "avg_r_net": 0.0707
  },
  "2021": {
   "trades": 2607,
   "avg_r_net": -0.0184
  },
  "2022": {
   "trades": 2219,
   "avg_r_net": -0.0991
  },
  "2023": {
   "trades": 2948,
   "avg_r_net": -0.0037
  },
  "2024": {
   "trades": 2564,
   "avg_r_net": -0.1378
  },
  "2025": {
   "trades": 1817,
   "avg_r_net": -0.1457
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
