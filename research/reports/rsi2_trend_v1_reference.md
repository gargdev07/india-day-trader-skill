# rsi2_trend@1: reference stage

Experiment E00010, 2026-11-03. Verdict: **FAIL**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 7684 | yes |
| average net R | > 0.0 | 0.0073 | yes |
| profit factor (net) | >= 1.1 | 1.039 | **no** |

```json
{
 "trades": 7684,
 "win_rate": 0.6225,
 "avg_r": 0.0533,
 "avg_r_net": 0.0073,
 "sum_r_net": 55.89,
 "profit_factor": 1.039,
 "max_drawdown_r": 158.47,
 "net_inr": 60357.57,
 "costs_inr": 336513.53,
 "avg_hold_days": 5.1,
 "data_ended": 1,
 "by_year": {
  "2020": {
   "trades": 679,
   "avg_r_net": 0.1194
  },
  "2021": {
   "trades": 2013,
   "avg_r_net": 0.0185
  },
  "2022": {
   "trades": 952,
   "avg_r_net": -0.0779
  },
  "2023": {
   "trades": 1396,
   "avg_r_net": 0.0396
  },
  "2024": {
   "trades": 1934,
   "avg_r_net": -0.0199
  },
  "2025": {
   "trades": 710,
   "avg_r_net": -0.0071
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
