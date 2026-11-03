# oversold_bounce@1: reference stage

Experiment E00009, 2026-11-03. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 2353 | yes |
| average net R | > 0.0 | 0.0415 | yes |
| profit factor (net) | >= 1.1 | 1.127 | yes |

```json
{
 "trades": 2353,
 "win_rate": 0.5223,
 "avg_r": 0.1026,
 "avg_r_net": 0.0415,
 "sum_r_net": 97.63,
 "profit_factor": 1.127,
 "max_drawdown_r": 72.28,
 "net_inr": 100351.33,
 "costs_inr": 139315.44,
 "avg_hold_days": 5.3,
 "data_ended": 0,
 "by_year": {
  "2020": {
   "trades": 83,
   "avg_r_net": 0.273
  },
  "2021": {
   "trades": 286,
   "avg_r_net": 0.0016
  },
  "2022": {
   "trades": 645,
   "avg_r_net": 0.0459
  },
  "2023": {
   "trades": 378,
   "avg_r_net": 0.0736
  },
  "2024": {
   "trades": 446,
   "avg_r_net": -0.0697
  },
  "2025": {
   "trades": 515,
   "avg_r_net": 0.0935
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
