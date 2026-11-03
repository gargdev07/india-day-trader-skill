# high52_trend@1: reference stage

Experiment E00011, 2026-11-03. Verdict: **PASS**.

| check | rule | value | pass |
| --- | --- | --- | --- |
| trades | >= 200 | 2873 | yes |
| average net R | > 0.0 | 0.1128 | yes |
| profit factor (net) | >= 1.1 | 1.305 | yes |

```json
{
 "trades": 2873,
 "win_rate": 0.3557,
 "avg_r": 0.1703,
 "avg_r_net": 0.1128,
 "sum_r_net": 324.2,
 "profit_factor": 1.305,
 "max_drawdown_r": 121.3,
 "net_inr": 350318.52,
 "costs_inr": 121193.27,
 "avg_hold_days": 22.8,
 "data_ended": 2,
 "by_year": {
  "2020": {
   "trades": 283,
   "avg_r_net": 0.3636
  },
  "2021": {
   "trades": 727,
   "avg_r_net": 0.1701
  },
  "2022": {
   "trades": 255,
   "avg_r_net": -0.1934
  },
  "2023": {
   "trades": 666,
   "avg_r_net": 0.3635
  },
  "2024": {
   "trades": 755,
   "avg_r_net": -0.0809
  },
  "2025": {
   "trades": 187,
   "avg_r_net": -0.1823
  }
 }
}
```

- Universe liquid200 is point in time (no survivorship from today's index lists); a stock whose data stops is closed at its last close and counted.
- Results are backtests on end-of-day data with modelled costs and slippage; they are evidence, not a forecast of profit.
- Reference run of an already rejected strategy: its status does not change.
