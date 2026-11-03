# bull_flag@1: reference stage

Experiment E00006, 2026-11-03. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 5031 | yes |
| average net R | > 0.0 | -0.0576 | **no** |
| profit factor (net) | >= 1.1 | 0.857 | **no** |

```json
{
 "trades": 5031,
 "win_rate": 0.4446,
 "avg_r": -0.0001,
 "avg_r_net": -0.0576,
 "sum_r_net": -289.85,
 "profit_factor": 0.857,
 "max_drawdown_r": 434.32,
 "net_inr": -281061.53,
 "costs_inr": 279928.2,
 "avg_hold_days": 5.1,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 687,
   "avg_r_net": 0.1236
  },
  "2021": {
   "trades": 1045,
   "avg_r_net": -0.094
  },
  "2022": {
   "trades": 873,
   "avg_r_net": -0.13
  },
  "2023": {
   "trades": 820,
   "avg_r_net": 0.0468
  },
  "2024": {
   "trades": 992,
   "avg_r_net": -0.1428
  },
  "2025": {
   "trades": 614,
   "avg_r_net": -0.0974
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
